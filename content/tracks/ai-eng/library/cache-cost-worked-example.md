---
title: Cache, latency và chi phí trên tác vụ thành công
summary: Tính bằng số giả có nhãn rõ và kiểm cache không vượt quyền hoặc giữ nguồn
  cũ.
category: Thực hành
level: intermediate
minutes: 55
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

Chia hai lượt đọc khoảng25–30 phút: key/lifecycle/TTL, rồi attempts/billing/hòa vốn. Dành riêng25–40 phút đổi số và kiểm ca biên; không gộp55 phút đọc vào một lesson25 phút. Các timestamp và phí dưới đây là fixture giả định, không chỉnh clock hệ thống hoặc dùng invoice thật.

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

## TTL local dùng cùng miền đồng hồ elapsed

TTL10 giây là thời gian đã trôi, không phải quyền truy cập hoặc ngày hết hạn pháp lý. Clock lịch có thể bị điều chỉnh: nếu lúc ghi wall-clock500, lúc đọc lại490 thì phép trừ cho tuổi âm dù request thực sự đến sau. Với cache chỉ sống trong cùng process, đo elapsed bằng `time.monotonic`, chốt valid khi now nhỏ hơn deadline; tại deadline là miss. Dùng [clock monotonic của Python](https://docs.python.org/3.14/library/time.html#time.monotonic), không lấy wall-clock trừ monotonic.

```python
from math import isfinite

def ttl_valid(created_mono, ttl, now_mono):
    values = [created_mono, ttl, now_mono]
    if any(type(v) not in (int, float) or not isfinite(v) for v in values):
        raise ValueError('finite_clock_values_required')
    if ttl < 0 or now_mono < created_mono:
        raise ValueError('invalid_elapsed_input')
    deadline = created_mono + ttl
    if not isfinite(deadline):
        raise ValueError('deadline_overflow')
    return now_mono < deadline

assert ttl_valid(100, 5, 104)
assert not ttl_valid(100, 5, 105)  # Exact expiry boundary.
assert not ttl_valid(100, 5, 106)
assert not ttl_valid(100, 0, 100)
created_wall, now_wall = 500, 490
assert now_wall < created_wall + 5  # Wall check alone would accept.
print('TTL elapsed expired despite wall-clock moving backward')
```

Trong ứng dụng cùng process, created_mono được ghi bằng `time.monotonic()` lúc tạo entry, now_mono đọc từ cùng clock khi lookup. Các số100/104/105 trong block chỉ giữ ca tính tay xác định. Không dùng clock sample này làm timestamp UTC hoặc đem deadline local lưu qua restart/chia cho máy khác. Cache bền hoặc nhiều máy cần contract expiry riêng, không suy nguồn gốc clock của một process có ý nghĩa toàn hệ.

TTL0 ở đây không được nhận tại thời điểm ghi; đó là policy boundary của bài, không gán cho mọi thư viện cache. Từ chối thời gian âm đã trôi/NaN hoặc clock trộn sai miền thay vì âm thầm kéo dài TTL. Không cần chỉnh đồng hồ máy để kiểm: inject số đọc giả vào hàm, còn runtime clock info có thể được ghi riêng. ACL phải được kiểm theo quyền hiện hành ngay cả khi TTL còn hạn; thu hồi quyền không chờ TTL hết.

## Tính chi phí cùng mẫu số

Giả sử workload có 10 tác vụ; 8 đạt rubric, 2 thất bại. Tổng usage gồm lần đầu và retry; đơn giá giả cho tổng chi phí 12 đơn vị. Cost per successful task là 12/8=1.5. Nếu lần sau cache giảm tổng chi phí còn 8 nhưng chỉ 4 tác vụ đúng vì dữ liệu cũ, con số trên thành công là 8/4=2: rẻ trên request nhưng kém trên nhiệm vụ.

Báo cost per attempted task riêng nếu cần, không đổi tên mẫu số. Nếu số thành công bằng 0, ghi undefined/N/A, không chia cho 1 để tránh lỗi rồi công bố con số đó. Replay không có usage inference nên ghi N/A; có thể báo số request mới bằng 0 và thời gian code local, không gắn giá API vào response synthetic.

## Phí xác nhận khác quote và unknown billing

Một attempt failed có thể đã phát sinh phí, nhưng không vì failed mà tự nhận chắc bị tính. Ngược lại, quote là giá ước lượng, không là khoản đã charged. Chốt trạng thái từng dòng đối soát: charged=true với phí đã xác nhận; charged=false không cộng quote; charged=None hoặc đã charged nhưng thiếu giá thì giữ unresolved. Báo known subtotal riêng, không tự đổi unknown thành0 rồi nhận đã có total cuối cùng.

Ví dụ giả định có hai khoản đã tính1.25 và0.75 đơn vị, quote9 đã xác nhận không charged, một timeout chưa đối soát. Có một task đạt rubric. Known subtotal là2, known subtotal/success là2 nhưng chưa biết final total. Dùng Decimal từ chuỗi để giữ các số thập phân của fixture, không dùng bảng giá hoặc đơn vị tiền thật.

```python
from decimal import Decimal, InvalidOperation

def billing_summary(attempts, successful_tasks):
    if type(successful_tasks) is not int or successful_tasks < 0:
        raise ValueError('invalid_success_count')
    if len({row['id'] for row in attempts}) != len(attempts):
        raise ValueError('duplicate_attempt_id')
    known, unresolved = Decimal(0), []
    for row in attempts:
        charged = row['charged']
        if charged is not None and type(charged) is not bool:
            raise ValueError('invalid_chargeability')
        if charged is None or (charged is True and row['units'] is None):
            unresolved.append(row['id'])
            continue
        if charged is False:
            continue
        if not isinstance(row['units'], str):
            raise ValueError('decimal_string_required')
        try:
            fee = Decimal(row['units'])
        except InvalidOperation:
            raise ValueError('invalid_fee') from None
        if not fee.is_finite() or fee < 0:
            raise ValueError('invalid_fee')
        known += fee
    return {'known_units': known,
            'known_ratio': known / successful_tasks if successful_tasks else None,
            'unresolved': unresolved, 'total_complete': not unresolved}

attempts = [{'id': 'x1', 'charged': True, 'units': '1.25'},
            {'id': 'x2', 'charged': True, 'units': '0.75'},
            {'id': 'y1', 'charged': False, 'units': '9'},
            {'id': 'z1', 'charged': None, 'units': None}]
summary = billing_summary(attempts, 1)
assert summary['known_units'] == summary['known_ratio'] == Decimal('2')
assert summary['unresolved'] == ['z1'] and not summary['total_complete']
assert billing_summary(attempts, 0)['known_ratio'] is None
print(summary)
```

Task rubric và attempt billing là hai bảng khác grain: retry có ID attempt riêng, nhưng task đạt không vì retry mà được đếm nhiều lần ở denominator. Đầu vào của hàm giả định danh sách attempts nằm đúng phạm vi manifest và successful_tasks đã được chấm độc lập. Kiểm unique attempt ID để tránh cộng trùng cùng invoice record; không loại mọi lỗi khỏi numerator hoặc cộng quote của dòng không charged. Bài chưa triển khai join invoice/provider, refund/credit âm, thuế, phí ngoài phạm vi hay currency conversion.

Tự kiểm charged=true nhưng units=None phải vào unresolved; tổng0.1+0.2 bằng Decimal0.3; fee âm/NaN, chargeability=1 thay bool và ID attempt trùng phải bị từ chối. Khi không có task đạt, ratio=None chứ không chia cho1. [Decimal](https://docs.python.org/3.14/library/decimal.html) có precision/context, không là số thực với độ chính xác vô hạn. Những số nhỏ ở đây tính exact được; với báo cáo thật cần chốt rounding/đơn vị và đối soát phần chưa xác nhận trước nhận final total.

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
