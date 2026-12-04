---
title: Cache, latency và chi phí trên tác vụ thành công
summary: Tính bằng số giả có nhãn rõ và kiểm cache không vượt quyền hoặc giữ nguồn
  cũ.
category: Thực hành
level: intermediate
minutes: 25
order: 65
concepts:
- ai/llm-observability
- ai/evaluation
- ai/llmops
tags:
- b6
- worked-example
---

# Tối ưu sau khi có số đo

Một trợ lý ticket chậm có thể do retrieval, model, retry hoặc hàng đợi. Cache giúp khi tái dùng kết quả đúng phạm vi, nhưng cũng có thể giữ dữ liệu đã xóa hoặc trả lời của khách A cho khách B. Học bài này sau ACL B3 và safety B4. Số dưới đây là minh họa tự chọn, không phải giá hoặc benchmark của nhà cung cấp.

## Phân biệt ba loại cache

Response cache lưu đáp án đã sinh, có thể bỏ qua inference. Retrieval cache lưu danh sách chunk theo query và snapshot/quyền, vẫn cần generate. Prompt caching của dịch vụ tái dùng phần xử lý prefix theo hợp đồng riêng; nó không mặc nhiên trả cùng đáp án hay miễn toàn chi phí. Không cộng cả ba thành một con số “cache hit” vì lợi ích và rủi ro khác nhau.

## Khóa cache chứa gì?

Đáp án phụ thuộc câu hỏi, tenant, principal/nhóm quyền, policy version, prompt version, model/config, corpus/index version và tham số retrieval. Có thể dùng hash của manifest thay nhét mọi giá trị vào key, nhưng hash phải đại diện đủ hợp đồng. Danh tính tới từ session backend; model không được tự đặt tenant để chọn cache.

```python
import hashlib
import json

def cache_key(query, tenant, scope, policy, prompt, index):
    value = [query, tenant, sorted(scope), policy, prompt, index]
    raw = json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(raw.encode()).hexdigest()

k1 = cache_key('hoàn tiền?', 'A', ['billing'], 'p1', 'v1', 'i1')
k2 = cache_key('hoàn tiền?', 'B', ['billing'], 'p1', 'v1', 'i1')
assert k1 != k2
```

Hàm này chỉ minh họa một phần key; khi model/config ảnh hưởng output, thêm chúng trước sử dụng thật. Hash key không ẩn danh nội dung value và không thay ACL lúc đọc. Nếu quyền bị thu hồi, tăng policy version/invalidate và kiểm lại; TTL còn 10 phút không có nghĩa được phép phục vụ tiếp 10 phút.

## Tính chi phí cùng mẫu số

Giả sử workload có 10 tác vụ; 8 đạt rubric, 2 thất bại. Tổng usage gồm lần đầu và retry; đơn giá giả cho tổng chi phí 12 đơn vị. Cost per successful task là 12/8=1.5. Nếu lần sau cache giảm tổng chi phí còn 8 nhưng chỉ 4 tác vụ đúng vì dữ liệu cũ, con số trên thành công là 8/4=2: rẻ trên request nhưng kém trên nhiệm vụ.

Báo cost per attempted task riêng nếu cần, không đổi tên mẫu số. Nếu số thành công bằng 0, ghi undefined/N/A, không chia cho 1 để tránh lỗi rồi công bố con số đó. Replay không có usage inference nên ghi N/A; có thể báo số request mới bằng 0 và thời gian code local, không gắn giá API vào response synthetic.

## N gồm lượt ghi đầu: hòa vốn khác rẻ hơn

Giả sử một nhóm request dùng cùng prefix, quyền và version, không bị TTL/eviction. Chi phí giả định cho toàn request đầu ghi cache là5 đơn vị, mỗi lượt cache read sau là1, không cache mỗi request là2. Đây là đơn vị bài tập, không phải bảng giá nhà cung cấp; lượt ghi đầu đã nằm trong N, không được tính thêm thành N+1 request. Tổng có cache là5+(N−1), không cache là2N. Dùng [Fraction trong Python](https://docs.python.org/3/library/fractions.html) để kiểm bằng phân số chính xác.

```python
from fractions import Fraction

def totals(n):
    if type(n) is not int or n < 1:
        raise ValueError('positive_request_count_required')
    cache = Fraction(5) + (n-1) * Fraction(1)
    plain = n * Fraction(2)
    return cache, plain

assert totals(1) == (5, 2)
assert totals(4) == (8, 8)
assert totals(5) == (9, 10)
not_more_expensive = next(n for n in range(1, 8) if totals(n)[0] <= totals(n)[1])
strictly_cheaper = next(n for n in range(1, 8) if totals(n)[0] < totals(n)[1])
assert not_more_expensive == 4
assert strictly_cheaper == 5
print(not_more_expensive, strictly_cheaper)  # 4 5
```

N=4 hòa vốn, chưa rẻ hơn; N=5 mới có tổng thấp hơn. Nếu yêu cầu “không đắt hơn”, dấu so là≤, khác yêu cầu “rẻ hơn” dùng<. Số liệu giả ở đây gộp toàn request; khi đọc hóa đơn thật phải tách đúng phí read/write, phần không cache, output và retry theo hợp đồng dịch vụ. Không gắn giá giả vào response replay hoặc gọi kết quả này là số tiền đã tiết kiệm thực tế.

Tự kiểm: nếu chỉ có ba request trước khi cache hết hạn thì tổng có cache7 so với không cache6, chưa hòa vốn. Nếu write lại giữa nhóm hoặc prefix thay đổi, chia nhóm theo lifecycle và tính lại, không tiếp tục áp ngưỡng4/5 cho mọi workload. So chất lượng/safety và chi phí mỗi tác vụ thành công cùng lúc; cache rẻ trên lượt gọi không đủ để chọn cấu hình.

## Đọc latency không nhầm

Giả sử năm thời gian là 10,20,30,40,100 ms. Theo nearest-rank, p50 ở hạng ceil(0.5×5)=3 nên bằng 30, p95 ở hạng 5 nên bằng 100. Phương pháp nội suy có thể khác, vì vậy ghi cách tính. Mẫu năm quan sát chỉ phục vụ tính tay, không kết luận p95 production.

So hai cấu hình trên cùng workload, tách warm/cold cache, ghi concurrency và lỗi/timeout. Hai call song song mỗi call 100 ms không buộc wall time bằng 200 ms; trace cần thời điểm để biết có chồng nhau. Streaming có thể cải thiện time-to-first-token nhưng không tự giảm tổng inference hoặc làm đáp án đúng hơn.

## Bài tự làm

Cache câu chính sách v1, sửa nguồn sang v2 rồi truy vấn lại: phải miss hoặc invalidation trước phục vụ. Sau đó thu hồi quyền và thử lại cùng query; không được lấy đáp án cũ. Xuất bảng attempts, successes, cache_hits, usage, chi phí và p50/p95, với N/A nơi chưa đo.

## Khi nào KHÔNG nên dùng

Không cache dữ liệu nhạy cảm nếu chưa có mô hình quyền và xóa. Không chọn cấu hình chỉ vì rẻ nhất khi safety fail. Đọc [release](/library/ai-eng/release-and-serving) để rollback cả cache/config tương thích.
