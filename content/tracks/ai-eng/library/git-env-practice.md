---
title: 'Môi trường Python, Git và secret: một lần dựng đủ để tái chạy'
summary: Tạo môi trường riêng, kiểm file trước commit và xử lý secret giả.
category: Thực hành
level: beginner
minutes: 15
order: 15
concepts:
- ai/evaluation
tags:
- b1
- worked-example
---

# Một repository thực hành có thể tái chạy

Bạn chuẩn hóa ticket trên máy mình nhưng người khác chạy lại không được vì thiếu thư viện hoặc dùng nhầm Python. Bài này tạo một môi trường có thể kiểm, đồng thời giữ credential ngoài Git. Thực hiện trong thư mục bài tập mới, không chạy `git init` hoặc thay lịch sử của repository công việc đang dùng.

## Biết đang chạy Python nào

Mở PowerShell tại thư mục bài tập. B1 chỉ dùng thư viện chuẩn nên không cần cài package; vẫn tạo môi trường để chuẩn bị các bậc sau. Các lệnh dưới đây không cần kích hoạt script môi trường, tránh phụ thuộc cấu hình execution policy của PowerShell.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -c "import sys; print(sys.executable)"
.\.venv\Scripts\python.exe clean_tickets.py
```

Dòng in executable phải chỉ tới `.venv\Scripts\python.exe` trong bài tập. Trên bash, interpreter tương ứng là `.venv/bin/python`. Nếu `python` không được tìm thấy, kiểm cài đặt và PATH trước; không tiếp tục cài package bằng một pip không biết thuộc interpreter nào. Khi cần dependency, dùng chính interpreter đó với `-m pip`.

Môi trường ảo tách package Python, không phải sandbox bảo mật. Nó không ngăn code đọc file hoặc gọi mạng theo quyền tài khoản đang chạy. Không đặt mã nguồn trong `.venv`, không copy thư mục này sang máy khác để thay việc dựng lại.

## File nào nên vào Git

Tạo `.gitignore` trước khi add file:

```gitignore
.venv/
.env
__pycache__/
*.pyc
practice-output/
```

Theo dõi mã nguồn, fixture giả, oracle, README và dependency cần thiết. `.env.example` chỉ chứa tên biến và giá trị giả, không chứa secret thật. Với dữ liệu thực tế, quyết định quyền chia sẻ trước khi commit; đổi đuôi file không bảo vệ nội dung.

Trong repository bài tập mới, chạy `git init` nếu chưa có repository. Sau khi sửa mã, đọc `git status --short`, `git diff`, rồi add từng file định gửi. Đọc `git diff --cached` trước commit. Tránh add toàn thư mục mà chưa xem danh sách. Một commit có mục tiêu rõ như “validate ticket date” giúp nối kết quả kiểm với phiên bản.

## Đọc cấu hình thay vì nhúng khóa

```python
import os

mode = os.environ.get('APP_MODE', 'offline')
key = os.environ.get('LLM_API_KEY')
if mode == 'live' and not key:
    raise RuntimeError('Missing LLM_API_KEY')
print({'mode': mode, 'has_key': bool(key)})
```

Ở B1 giữ mode offline. `has_key` chỉ báo có cấu hình, không in giá trị. Không dùng chuỗi secret trong URL, exception, screenshot hoặc tên file. Khi test, dùng key giả `api_fake_DO_NOT_LOG` rồi kiểm output không chứa chuỗi đó.

## Khi lỡ theo dõi secret

`.gitignore` không làm một file đã tracked biến mất khỏi lịch sử. Trước tiên ngừng sử dụng và thu hồi/đổi credential thật qua hệ thống cấp khóa; xóa dòng khỏi phiên bản mới chưa vô hiệu khóa đã lộ. Với bài tập, dùng secret giả để học nhận diện tình huống, không thực hành thu hồi trên tài khoản công việc. Việc sửa lịch sử repository chia sẻ cần phối hợp riêng, không chạy lệnh phá lịch sử theo bài này.

## Tự kiểm trước khi đi tiếp

Đóng terminal, mở lại và chạy mã bằng đường dẫn interpreter đã ghi. Đọc diff staged và xác nhận chỉ có mã/fixture giả. Kiểm `.env` không nằm trong danh sách tracked của repository bài tập. README phải nêu Python version đã kiểm, lệnh chạy, input và expected output. Khi thêm dependency B2, ghi version đã dùng; không coi “máy tôi chạy được” là manifest môi trường.

## Khi nào KHÔNG nên dùng

Không coi venv hay gitignore là hệ thống quản lý secret production. Xem [venv chính thức](https://docs.python.org/3/library/venv.html) và [gitignore](https://git-scm.com/docs/gitignore) cho hành vi công cụ; bài HTTP tiếp theo xử lý cấu hình khi gọi dịch vụ.
