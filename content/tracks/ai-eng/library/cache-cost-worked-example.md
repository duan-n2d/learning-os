---
title: Cache, latency và chi phí trên tác vụ thành công
summary: Tính bằng số giả có nhãn rõ và kiểm cache không vượt quyền hoặc giữ nguồn
  cũ.
category: Thực hành
level: intermediate
minutes: 15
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

## Đọc latency không nhầm

Giả sử năm thời gian là 10,20,30,40,100 ms. Theo nearest-rank, p50 ở hạng ceil(0.5×5)=3 nên bằng 30, p95 ở hạng 5 nên bằng 100. Phương pháp nội suy có thể khác, vì vậy ghi cách tính. Mẫu năm quan sát chỉ phục vụ tính tay, không kết luận p95 production.

So hai cấu hình trên cùng workload, tách warm/cold cache, ghi concurrency và lỗi/timeout. Hai call song song mỗi call 100 ms không buộc wall time bằng 200 ms; trace cần thời điểm để biết có chồng nhau. Streaming có thể cải thiện time-to-first-token nhưng không tự giảm tổng inference hoặc làm đáp án đúng hơn.

## Bài tự làm

Cache câu chính sách v1, sửa nguồn sang v2 rồi truy vấn lại: phải miss hoặc invalidation trước phục vụ. Sau đó thu hồi quyền và thử lại cùng query; không được lấy đáp án cũ. Xuất bảng attempts, successes, cache_hits, usage, chi phí và p50/p95, với N/A nơi chưa đo.

## Khi nào KHÔNG nên dùng

Không cache dữ liệu nhạy cảm nếu chưa có mô hình quyền và xóa. Không chọn cấu hình chỉ vì rẻ nhất khi safety fail. Đọc [release](/library/ai-eng/release-and-serving) để rollback cả cache/config tương thích.
