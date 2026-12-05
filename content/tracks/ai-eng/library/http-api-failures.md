---
title: HTTP và lỗi API có giới hạn
summary: Phân biệt lỗi HTTP với trạng thái công việc; chạy job API local và tính lịch retry trong ngân sách.
category: Công cụ
level: beginner
minutes: 50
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

## B1: SQL tối thiểu để chạy ledger

Ví dụ tiếp theo dùng SQLite trong thư viện chuẩn Python để quan sát trạng thái và rollback. Trước khi chạy, hãy nhận diện các lệnh dưới đây. Ta chỉ cần đọc được cách chương trình lưu và tra một tác vụ; bài SQL chính của track sẽ học truy vấn và đánh giá kết quả sâu hơn.

- `sqlite3.connect(':memory:')` tạo DB tạm trong bộ nhớ. Đóng connection là mất DB này, nên fixture chỉ minh họa trong một lần chạy; nó chưa là ledger bền qua restart.
- `CREATE TABLE` tạo bảng gồm các hàng và cột. Bảng `operation` lưu key, payload, state, result; bảng `effect` ghi các key đã có hiệu ứng local. `TEXT` là kiểu lưu chuỗi. `PRIMARY KEY` giữ key duy nhất trong các input không rỗng mà hàm xử lý đã kiểm; `CHECK` giới hạn state được lưu là pending hoặc committed.
- `INSERT INTO ... VALUES (...)` thêm hàng. Trong fixture, thêm một hàng vào `effect` đại diện cho một hiệu ứng; không có email hay request HTTP thật được gửi từ thao tác đó.
- `SELECT payload, state, result ... WHERE key=?` đọc ba cột của đúng key. `.fetchone()` trả một tuple nếu tìm thấy hàng, hoặc `None` khi không có hàng. Vì thế `row[0]`, `row[1]`, `row[2]` lần lượt là payload, state, result. Trạng thái absent không phải một hàng mang chữ absent: nó là kết quả không có hàng theo quy ước của ledger đầy đủ.
- Dấu `?` là chỗ truyền giá trị riêng khỏi câu SQL; `(key,)` là tuple Python một phần tử để đưa key vào chỗ đó. Không ghép key trực tiếp vào chuỗi SQL. Placeholder không tự cấp quyền đọc bảng.
- `BEGIN IMMEDIATE` mở write transaction trước khi đọc/đặt chỗ; `COMMIT` chốt thay đổi của transaction, `ROLLBACK` bỏ thay đổi chưa chốt trong transaction đó. Với DB tạm này, commit vẫn không biến dữ liệu thành bền qua restart. Khi dùng DB chia sẻ, mở write transaction có thể gặp lỗi bận; fixture chưa giải quyết điều phối nhiều process.

Về Python, `open_ledger()` trả cặp `(db, handle)`. Hàm `handle` được định nghĩa bên trong và giữ tham chiếu tới connection `db`; gọi nó là dùng connection đó để xử lý key. `try/finally` ở ví dụ bảo đảm đóng DB khi xong. Không gọi `handle` sau khi đã đóng connection.

Tự kiểm trước khi đọc tiếp: chỉ ra lệnh nào thêm hiệu ứng, lệnh nào chỉ đọc trạng thái, `fetchone()` biểu diễn không có hàng thế nào, và vì sao rollback hàng trong DB chưa thu hồi được email đã gửi bên ngoài. Phần chuẩn bị này nằm trong 50 phút đọc của bài; không thay đổi 25–40 phút thực hành ledger được ghi ở phần sau.

## B1: timeout, ledger và kết quả đã lưu

Sau timeout, client chỉ biết chưa nhận đủ phản hồi. Nó chưa biết server chưa nhận request, đang xử lý hay đã hoàn tất. Vì vậy “dùng lại key” mới là một phần của cách phục hồi: còn phải đọc trạng thái có thẩm quyền và biết server cam kết điều gì với key đó. Một API không công bố hợp đồng idempotency không tự có hợp đồng này chỉ vì client gửi header mang tên `Idempotency-Key`.

Ví dụ này dành khoảng **25–40 phút thực hành thêm**, ngoài bài kiểm cuối bài. Tưởng tượng tác vụ tạo bản xuất dữ liệu có mã A/B/C. Sổ trạng thái, gọi là **ledger**, giữ key, payload, trạng thái và kết quả. Ta giả định ledger đầy đủ, không hết hạn key, và việc kiểm rồi đặt chỗ theo key là nguyên tử: không có khoảng hở cho một yêu cầu khác chen vào để tạo thêm cùng tác vụ. Đây là quy ước của fixture, chưa phải đặc tính của nhà cung cấp API thực.

| Trạng thái tra được | Điều client có thể kết luận | Hành động theo quy ước của bài |
|---|---|---|
| `pending` | Tác vụ đã có chỗ trong ledger, chưa có kết quả cuối | Giữ key, chờ hoặc tra tiếp trong ngân sách; không tạo hiệu ứng mới |
| `committed` | Kết quả cuối đã được lưu | Trả lại kết quả đó, không chạy lại hiệu ứng |
| `absent` | Không có tác vụ mang key trong ledger đầy đủ của fixture | Đặt chỗ bằng chính key rồi thực hiện |
| Không tra được trạng thái tin cậy | Chưa xác định được một trong ba trạng thái trên | Giữ trạng thái chưa rõ; không tự diễn giải thành `absent` |

Trong dịch vụ thật, record có thể đã hết hạn, status replica có thể chậm hoặc người gọi có thể không có quyền tra. “Không thấy” khi ấy chưa chứng minh chưa có hiệu ứng. Key còn phải gắn với đúng phạm vi người gọi và đúng payload; cùng key nhưng nội dung khác phải đi theo chính sách xung đột đã công bố. Không đổi key chỉ để vượt lỗi vì key mới có thể được coi là tác vụ mới.

Đoạn sau dùng **SQLite trong bộ nhớ**, chỉ có hiệu ứng là thêm một hàng vào bảng `effect`. `PRIMARY KEY` ngăn hai hàng cùng key. `BEGIN IMMEDIATE` mở transaction trước khi đọc/đặt chỗ; ghi hiệu ứng và kết quả nằm trong cùng transaction. Tham số `fail_before_commit` chỉ dùng tiêm lỗi để kiểm rollback. Chạy nguyên khối bằng Python chuẩn, không cần API key hoặc thư viện ngoài.

```python
import sqlite3

def open_ledger():
    db = sqlite3.connect(':memory:', isolation_level=None)
    db.executescript("""
        CREATE TABLE operation(
            key TEXT PRIMARY KEY, payload TEXT NOT NULL,
            state TEXT NOT NULL CHECK(state IN ('pending', 'committed')),
            result TEXT
        );
        CREATE TABLE effect(key TEXT PRIMARY KEY);
        INSERT INTO operation VALUES
            ('A', 'p1', 'pending', NULL),
            ('B', 'p2', 'committed', 'R7');
        INSERT INTO effect VALUES ('B');
    """)

    def handle(key, payload, fail_before_commit=False):
        if any(type(x) is not str or not x.strip() for x in (key, payload)):
            raise ValueError('nonempty_key_and_payload_required')
        db.execute('BEGIN IMMEDIATE')
        try:
            row = db.execute(
                'SELECT payload, state, result FROM operation WHERE key=?',
                (key,),
            ).fetchone()
            if row is not None:
                if row[0] != payload:
                    raise ValueError('payload_conflict')
                reply = ('pending', None) if row[1] == 'pending' else (
                    'replayed', row[2]
                )
            else:
                db.execute("INSERT INTO operation VALUES (?, ?, 'pending', NULL)",
                           (key, payload))
                db.execute('INSERT INTO effect VALUES (?)', (key,))
                if fail_before_commit:
                    raise ValueError('injected_failure')
                result = 'R-' + key
                db.execute("UPDATE operation SET state='committed', result=? WHERE key=?",
                           (result, key))
                reply = ('executed', result)
            db.execute('COMMIT')
            return reply
        except BaseException:
            db.execute('ROLLBACK')
            raise

    return db, handle

db, handle = open_ledger()
try:
    replies = [handle('A', 'p1'), handle('B', 'p2'), handle('C', 'p3')]
    assert replies == [('pending', None), ('replayed', 'R7'), ('executed', 'R-C')]
    assert handle('C', 'p3') == ('replayed', 'R-C')
    assert db.execute('SELECT key FROM effect ORDER BY key').fetchall() == [('B',), ('C',)]
    print(replies)
finally:
    db.close()
```

Đọc kết quả theo từng key: A không sinh thêm hàng hiệu ứng; B nhận lại `R7`; C tạo một hàng và lần gọi tiếp theo nhận lại `R-C`. `replayed` nghĩa là phục vụ lại kết quả, không phải thực hiện lại tác vụ. Client có thể chưa nhận response đầu tiên của C, nhưng ledger đã lưu kết quả trong fixture này.

Tự thêm ba ca trước khi đánh dấu làm được: gọi B với payload khác phải báo `payload_conflict`; gọi D với `fail_before_commit=True` phải không để lại hàng D ở cả hai bảng; sau lỗi đó, gọi lại D bình thường phải tạo đúng một hiệu ứng. So trạng thái bảng trước/sau, đừng chỉ kiểm rằng exception có xuất hiện. Nếu thay `payload` bằng JSON thực, phải định nghĩa cách so payload có cùng nghĩa; ví dụ chuỗi này chưa giải quyết canonical JSON hay dữ liệu nhạy cảm.

Giới hạn quan trọng: SQLite có thể rollback hàng trong transaction này, nhưng không thu hồi email đã gửi hoặc HTTP request đã tới hệ thống khác. Nếu đặt việc gửi email giữa hai câu SQL rồi process chết, bản mẫu không bảo đảm exactly-once cho email. Cũng chưa kiểm tranh chấp nhiều process, độ bền sau restart hay chính sách hết hạn key. Đối chiếu [transaction của Python sqlite3](https://docs.python.org/3.14/library/sqlite3.html#transaction-control) khi thay đổi cách mở transaction; không lấy kết quả fixture làm bảo đảm cho mọi DB hoặc API.

Trước `python-api-checkpoint`, hãy tự giải thích được vì sao pending khác absent, vì sao committed trả kết quả cũ, và khi nào trạng thái tra cứu chưa đủ tin cậy để quyết định retry. Không cần học graph, Pydantic hoặc huấn luyện model cho phần này.

## Bài kiểm 25 phút
Chuẩn bị bốn fixture: 200 với JSON đúng, 200 với HTML, 401, và timeout sau khi gửi. Viết kết quả kỳ vọng trước khi chạy. Với mỗi ca, ghi lớp lỗi, quyết định retry và số call tối đa. Thêm một ca 429 có thời gian chờ vượt deadline để chứng minh tác vụ vẫn dừng. Chỉ đánh dấu hoàn tất khi mọi nhánh có trạng thái cuối kiểm được.

## Khi nào KHÔNG nên dùng
Không cần mạng thật cho unit test parser hoặc nhánh timeout. Không dùng retry để che lỗi quyền, sai schema cố định hoặc nguồn dữ liệu thiếu. Mock giúp kiểm code quanh API; kết quả mock không chứng minh chất lượng của dịch vụ thật. Đọc tiếp [chia tập và leakage](/library/ai-eng/splits-and-leakage) trước khi chọn cấu hình bằng số đo.
