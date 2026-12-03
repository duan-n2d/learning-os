---
title: 'Service local: giới hạn công việc và thử lỗi dependency'
summary: Dựng endpoint nhỏ bằng Python stdlib, thử success, quá tải và lỗi mà không
  thuê máy chủ.
category: Thực hành
level: intermediate
minutes: 15
order: 65
concepts:
- ai/llm-observability
- ai/llmops
- ai/evaluation
tags:
- b6
- worked-example
---

# Từ hàm Python đến endpoint local

Bài này phục vụ học hợp đồng HTTP và giới hạn công việc, không đưa demo lên Internet. Bạn đã có ứng dụng B5; đầu tiên bọc một hàm giả để kiểm service, sau đó thay bằng adapter của mình. Chạy trong repository thực hành riêng, chỉ bind 127.0.0.1 và dùng dữ liệu giả.

## Server tối thiểu chạy được

```python
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore
import json
import time

slots = BoundedSemaphore(2)

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # bài tập không ghi raw request vào access log

    def do_GET(self):
        if self.path not in ('/health', '/work', '/fail'):
            self.reply(404, {'status': 'not_found'})
            return
        if self.path == '/health':
            self.reply(200, {'status': 'ok'})
            return
        if not slots.acquire(blocking=False):
            self.reply(429, {'status': 'overloaded'})
            return
        try:
            if self.path == '/fail':
                raise TimeoutError('synthetic_dependency')
            time.sleep(0.2)  # công việc giả có thời gian hữu hạn
            self.reply(200, {'status': 'success'})
        except TimeoutError:
            self.reply(504, {'status': 'dependency_timeout'})
        finally:
            slots.release()

    def reply(self, status, body):
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
```

Lưu thành `serve_lab.py`, chạy `python serve_lab.py`. Mở terminal khác và dùng Python `urllib.request.urlopen('http://127.0.0.1:8765/health', timeout=2)` để đọc response. Dừng bằng Ctrl+C. Nếu port đã dùng, chọn port khác và sửa URL cùng lúc; không dừng dịch vụ khác chỉ để chạy bài tập.

## Ba loại kết quả cần nhìn thấy

GET /health trả 200 và status ok. GET /work khi còn slot trả 200 sau khoảng 0.2 giây giả lập. GET /fail trả 504 với mã lỗi gọn, không lộ exception message. Khi nhiều /work đồng thời vượt hai slot, request bị từ chối nhanh bằng 429 thay vì xếp hàng công việc vô hạn.

Đây là giới hạn hai công việc đang xử lý, không phải hai request mỗi giây. Health không tiêu slot công việc. ThreadingHTTPServer vẫn tạo handler thread theo kết nối, nên semaphore này chưa tạo pool thread hoặc hàng đợi mạng giới hạn hoàn chỉnh. Không dùng bài demo để tuyên bố chống quá tải production. Khi học queue riêng, cần giới hạn cả số phần tử chờ và thời gian chờ, không chỉ active workers.

## Timeout không tự hủy công việc

Timeout ở client chỉ chặn client chờ, không tự chứng minh server đã dừng. Khi thay sleep bằng model/tool thật, đặt timeout tại dependency và deadline tổng, truyền cancellation nếu adapter hỗ trợ, giải phóng slot trong mọi nhánh. Một thread bị timeout bên ngoài vẫn có thể tiếp tục chạy; không tạo retry vô hạn để bù. Test dependency giả trước khi dùng quota thật.

## Bằng chứng cho dự án B6

Lưu cấu hình port, giới hạn active work, timeout client/dependency và schema response. Chạy success, fail, quá tải, đường dẫn lạ và khởi động lại service. Ghi task/status/duration đã che dữ liệu; trace pipeline trong ứng dụng cần được nối cùng request, không chỉ một dòng access log. Với /fail, expected là slot được trả lại để request kế tiếp vẫn chạy.

## Bài tự làm và đáp án tự kiểm

Gửi năm /work bằng năm client đồng thời; có thể nhận success và overloaded tùy lịch chạy, nhưng tối đa hai work ở đoạn xử lý cùng lúc. Không đòi chính xác ba 429 nếu client khởi chạy lệch thời điểm. Thêm bộ đếm active dưới lock để đo invariant; kết quả không được âm sau lỗi. Sau /fail, gọi /work và xác nhận success.

## Khi nào KHÔNG nên dùng

Theo [tài liệu http.server](https://docs.python.org/3/library/http.server.html), không dùng demo này làm máy chủ công khai cho người dùng thật hoặc xử lý secret. Bài không có xác thực, TLS hay vận hành production; mục tiêu là hiểu ranh giới tài nguyên và hợp đồng lỗi. Xem [release và serving](/library/ai-eng/release-and-serving) để ghi phạm vi trước khi đưa vào portfolio.
