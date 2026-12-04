---
title: HTTP và lỗi API có giới hạn
summary: Phân biệt lỗi HTTP với trạng thái công việc; chạy job API local và tính lịch retry trong ngân sách.
category: Công cụ
level: beginner
minutes: 25
order: 10
concepts:
- ai/evaluation
- ai/data-leakage
tags:
- b1
---

# HTTP và lỗi API có giới hạn

Dùng bài này khi chương trình Python cần nhận dữ liệu từ một dịch vụ qua HTTP. Một lời gọi thành công có nhiều lớp: kết nối được, server xử lý request, body đọc được, JSON phân tích được và dữ liệu phù hợp nghiệp vụ. Đừng gộp tất cả thành một nhãn thành công chỉ vì status bằng 200. Trong bài thực hành, dùng mock local hoặc phản hồi ghi sẵn để quan sát từng lớp mà không cần API trả phí.

## Hợp đồng request và response
Chốt method, URL, header cần thiết, body và kiểu phản hồi trước khi viết vòng retry. GET thường diễn đạt đọc tài nguyên; thao tác tạo hoặc sửa phải theo hợp đồng endpoint cụ thể. Content-Type là thông tin về định dạng, không phải bằng chứng dữ liệu đúng. Không đưa token vào query string vì URL thường được ghi trong access log. Đọc secret từ môi trường và kiểm việc che dữ liệu trong exception.

## Timeout khác thất bại nghiệp vụ
Connection timeout giới hạn thiết lập kết nối; read timeout theo hợp đồng client giới hạn chờ dữ liệu. Cả hai chưa thay một deadline cho toàn tác vụ. Một phản hồi không tìm thấy mã đơn có thể là kết quả nghiệp vụ hợp lệ; credential sai cần sửa cấu hình. Với lỗi tạm thời, retry có giới hạn, backoff và jitter. Tôn trọng Retry-After nếu phù hợp deadline, không ngủ vô hạn sau mỗi lỗi.

## Ví dụ và số lần thử
Ví dụ “Retry the lookup at most twice.” (Thử lại tra cứu tối đa hai lần.) nghĩa là lần gọi đầu cộng hai lần thử lại: nhiều nhất ba lần gọi. Ghi attempt_count để không nhầm retry với tổng lần thử. Nếu thao tác tạo đơn bị timeout sau khi gửi, chưa biết server đã tạo hay chưa. Dùng khóa idempotency nếu server hỗ trợ và đối soát trạng thái; gửi lại bằng khóa mới có thể tạo hai đơn.

## Lỗi thường gặp
Một handler bắt mọi exception rồi trả dict rỗng làm downstream tưởng thành công. Thay vào đó trả trạng thái lỗi có mã, khả năng retry và thông điệp đã che dữ liệu. Một lỗi JSON không nhất thiết được sửa bằng gọi lại vô hạn: server có thể đang trả HTML ở sai endpoint. Log metadata cần thiết như status và thời gian, tránh lưu credential hoặc toàn body nhạy cảm.

## Một lần tra cứu đơn hàng

Client muốn đọc đơn 0012: `GET /orders/0012`, header `Accept: application/json`, không có body. Response minh họa là status 200, `Content-Type: application/json`, body `{"id":"0012","state":"paid"}`. Parser phải giữ ID dạng chuỗi. Cùng status nhưng body `<html>maintenance</html>` là lỗi parse; không được trả state rỗng rồi coi thành công.

| Tín hiệu | Hành động mẫu | Trạng thái cuối |
| --- | --- | --- |
| 200, JSON đúng schema | Trả dữ liệu | success |
| 200, HTML | Ghi mã parse_error, điều tra endpoint | error |
| 401 | Kiểm cấu hình xác thực, không retry tự động | error |
| 429, còn deadline | Chờ theo Retry-After và giới hạn attempt | success/error |
| 500 ở GET | Retry giới hạn nếu hợp đồng cho phép | success/error |
| Timeout sau POST tạo đơn | Đối soát/idempotency trước gửi lại | uncertain/error |

Với deadline 5 giây nhưng Retry-After 30 giây, dừng vì ngân sách thay vì chờ đủ. Bài B1 có thể dùng danh sách status/body viết tay, chưa phải dựng HTTP server.

## 202 Accepted: giữ mã job, chưa công nhận đã hoàn thành

Một API xuất dữ liệu có thể nhận `POST /exports` và trả `202` cùng `{"job_id":"J1","state":"pending"}`. `202` cho biết request đã được nhận để xử lý; chưa chứng minh có kết quả, cũng chưa bảo đảm xử lý cuối cùng thành công. Trong hợp đồng ví dụ này, `GET /exports/J1` là nơi đọc trạng thái. Endpoint đó có thể trả `200` với `state=pending`: HTTP request đọc trạng thái thành công, nhưng công việc xuất dữ liệu vẫn chưa xong. Chỉ `state=done` cùng `result_id` hợp lệ mới đạt điều kiện bài này.

Đường dẫn status, tên field, trạng thái lỗi và chính sách poll phải đến từ hợp đồng API; HTTP không tự quy định mọi job đều có `job_id` hoặc endpoint như trên. Khi hết ngân sách mà job còn pending, giữ mã job để đối soát sau. Không tạo job mới bằng cách POST lặp mỗi lần thấy pending. Timeout ở POST còn cần xử lý tình huống chưa biết server đã nhận hay chưa, như phần idempotency ở trên.

Lưu đoạn sau thành `export_job_local.py` rồi chạy. Server chỉ nghe loopback, không cần tài khoản hay API trả phí. Fixture trả pending ở lần đọc đầu và done ở lần đọc thứ hai. Đây là API mẫu do bài tự định nghĩa, không phải dịch vụ xuất dữ liệu thật.

```python
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen

seen = []

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body):
        raw = json.dumps(body).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        seen.append(('POST', self.path))
        if self.path != '/exports':
            self.reply(404, {'error': 'not_found'})
            return
        self.reply(202, {'job_id': 'J1', 'state': 'pending'})

    def do_GET(self):
        seen.append(('GET', self.path))
        if self.path != '/exports/J1':
            self.reply(404, {'error': 'not_found'})
            return
        polls = sum(method == 'GET' for method, _ in seen)
        body = {'state': 'pending'} if polls == 1 else {
            'state': 'done', 'result_id': 'R1'}
        self.reply(200, body)

def run_job(base):
    deadline = time.monotonic() + 2.0

    def send(path, method='GET'):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('budget_exhausted')
        request = Request(base + path, method=method)
        with urlopen(request, timeout=min(0.5, remaining)) as response:
            return response.status, json.load(response)

    status, accepted = send('/exports', 'POST')
    if status != 202 or accepted != {'job_id': 'J1', 'state': 'pending'}:
        raise ValueError('accept_contract')
    for attempt in range(3):
        if attempt:
            if deadline - time.monotonic() <= 0.01:
                return {'state': 'budget_exhausted', 'job_id': 'J1'}
            time.sleep(0.01)  # Nhip poll ngan chi de fixture chay nhanh.
        _, body = send('/exports/J1')
        if body.get('state') == 'done':
            if not isinstance(body.get('result_id'), str) or not body['result_id']:
                raise ValueError('result_contract')
            return body
        if body.get('state') != 'pending':
            raise ValueError('unexpected_job_state')
    return {'state': 'pending', 'job_id': 'J1', 'reason': 'poll_limit'}

server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
try:
    result = run_job('http://127.0.0.1:' + str(server.server_port))
    assert result == {'state': 'done', 'result_id': 'R1'}
    assert seen == [('POST', '/exports'), ('GET', '/exports/J1'),
                    ('GET', '/exports/J1')]
    print(result)
finally:
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)
```

Đọc trace `seen`: đúng một lần tạo job, hai lần đọc cùng job; 202 và pending không bị đổi nhầm thành done. Sửa fixture để mọi GET đều pending: kết quả phải giữ `J1`, có lý do `poll_limit` sau ba lần GET. Sửa done thành `result_id` rỗng: phải báo `result_contract`. Giới hạn poll và deadline là hai giới hạn riêng, chạm giới hạn nào trước thì không lên lịch thêm request.

`urlopen(timeout=...)` không phải cơ chế hủy cứng toàn tác vụ: response chậm nhỏ giọt, đọc body và parse còn có thể tiêu thời gian. Mã này kiểm ngân sách trước khi lên lịch, và chạy fixture ngắn đã biết; chưa chứng minh deadline tuyệt đối với server bất kỳ. Ở client thực tế cần giới hạn kích thước body, kiểm hợp đồng status/Content-Type, chiến lược lỗi mạng, redirect/quyền truy cập và khả năng hủy đọc. Không nhận URL status tùy ý từ nguồn không tin rồi gửi credential tới đó.

## Retry-After có thể là số giây hoặc ngày HTTP

Ví dụ `Retry-After: 12` yêu cầu chờ 12 giây; `Retry-After: Fri, 04 Dec 2026 12:00:12 GMT` dùng một thời điểm. Với giả định client nhận response lúc `12:00:00 GMT` và đồng hồ đồng bộ, thời gian chờ là 12 giây. Nếu chỉ còn 5 giây thì không lên lịch retry trong tác vụ này, cũng không tự rút ngắn chờ thành 5 giây để gọi sớm. Đoạn độc lập sau tính lịch, không gửi request và không ngủ thật:

```python
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

def retry_after_seconds(value, now):
    value = value.strip()
    if value.isascii() and value.isdecimal():
        return int(value)
    try:
        target = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError('invalid_retry_after') from exc
    if target.tzinfo is None or now.tzinfo is None:
        raise ValueError('timezone_required')
    return max(0.0, (target - now).total_seconds())

now = datetime(2026, 12, 4, 12, 0, 0, tzinfo=timezone.utc)
assert retry_after_seconds('12', now) == 12
wait = retry_after_seconds('Fri, 04 Dec 2026 12:00:12 GMT', now)
assert wait == 12
remaining = 5
assert wait > remaining  # Khong sleep/retry; ghi budget_exhausted.
assert retry_after_seconds('Fri, 04 Dec 2026 11:59:59 GMT', now) == 0
```

Đây là parser tối thiểu cho các input hợp đồng đã cho; thư viện email parser có thể nhận dạng ngày rộng hơn grammar HTTP, nên chưa phải validator HTTP-date nghiêm ngặt. Header sai phải đi qua nhánh lỗi hoặc fallback backoff đã định nghĩa, không mặc nhiên retry tức thì. Ngày quá khứ cho thời gian chờ tối thiểu bằng 0 trong ví dụ; vẫn phải áp giới hạn attempts, nhịp poll/backoff và ngân sách request. Chênh lệch đồng hồ có thể làm phép trừ sai. Dùng thời gian UTC có timezone để diễn giải header; dùng đồng hồ monotonic để đo ngân sách đã trôi, vì đồng hồ hệ thống có thể bị điều chỉnh. Muốn bắt đầu một request còn cần ngân sách thực hiện nó, không chỉ đủ thời gian ngủ.

Đối chiếu [ngữ nghĩa 202 trong RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) và [Retry-After trong RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3).

## Bài kiểm 25 phút
Chuẩn bị bốn fixture: 200 với JSON đúng, 200 với HTML, 401, và timeout sau khi gửi. Viết kết quả kỳ vọng trước khi chạy. Với mỗi ca, ghi lớp lỗi, quyết định retry và số call tối đa. Thêm một ca 429 có thời gian chờ vượt deadline để chứng minh tác vụ vẫn dừng. Chỉ đánh dấu hoàn tất khi mọi nhánh có trạng thái cuối kiểm được.

## Khi nào KHÔNG nên dùng
Không cần mạng thật cho unit test parser hoặc nhánh timeout. Không dùng retry để che lỗi quyền, sai schema cố định hoặc nguồn dữ liệu thiếu. Mock giúp kiểm code quanh API; kết quả mock không chứng minh chất lượng của dịch vụ thật. Đọc tiếp [chia tập và leakage](/library/ai-eng/splits-and-leakage) trước khi chọn cấu hình bằng số đo.
