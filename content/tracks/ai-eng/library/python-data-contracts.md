---
title: Đọc CSV, chuẩn hóa JSON và giữ dữ liệu lỗi
summary: Tự chạy một pipeline ticket nhỏ với hợp đồng và kết quả kiểm được.
category: Thực hành
level: beginner
minutes: 20
order: 15
concepts:
- ai/evaluation
- ai/data-leakage
tags:
- b1
- worked-example
---

# Từ file ticket đến dữ liệu dùng được

Bạn nhận file hỗ trợ khách hàng và cần dùng lại ở B2–B4. Việc đầu tiên là xác định một hàng có nghĩa gì, trường nào bắt buộc và lỗi được xử lý ra sao. Bài này dùng Python thuần, chưa cần pandas, Pydantic hay LLM. Lưu mã trong repository thực hành riêng rồi chạy bằng `python clean_tickets.py`.

## Hợp đồng trước khi viết hàm

Mỗi hàng là một ticket. `ticket_id` và `customer_id` là chuỗi không rỗng; ID không được đổi thành số. `category` nhận billing, technical hoặc account; `priority` nhận low, normal hoặc high. `due_date` bắt buộc có khóa nhưng nhận null nếu chưa biết ngày. Không suy ngày hạn từ ngày nhận email. Một hàng thiếu khóa là lỗi hợp đồng; một ngày chưa xác định là dữ kiện thiếu được phép.

CSV không có kiểu null riêng: phải chốt cách diễn giải ô rỗng trước khi đọc. Ở đây chỉ ô due_date rỗng được đổi thành None. Không biến mọi chuỗi rỗng thành null vì ticket_id rỗng phải bị từ chối. Chuỗi `"NULL"` không tự động có nghĩa None. Giữ quy tắc này trong README để người khác tái chạy được.

## Ví dụ chạy được

```python
import csv
import io
import json
from datetime import date

raw = "ticket_id,customer_id,category,priority,due_date\nT001,A,billing,high,\nT002,B,account,normal,2026-01-20\n"

def normalize(row):
    required = {'ticket_id', 'customer_id', 'category', 'priority', 'due_date'}
    if set(row) != required:
        raise ValueError('fields')
    out = dict(row)
    for key in ('ticket_id', 'customer_id'):
        if not isinstance(out[key], str) or not out[key].strip():
            raise ValueError(key)
        out[key] = out[key].strip()
    if out['category'] not in {'billing', 'technical', 'account'}:
        raise ValueError('category')
    if out['priority'] not in {'low', 'normal', 'high'}:
        raise ValueError('priority')
    value = out['due_date']
    if value == '':
        value = None
    if value is not None:
        if not isinstance(value, str):
            raise ValueError('due_date')
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError('date_format')
    out['due_date'] = value
    return out

clean = [normalize(r) for r in csv.DictReader(io.StringIO(raw))]
assert clean[0]['ticket_id'] == 'T001'
assert clean[0]['due_date'] is None
assert json.loads(json.dumps(clean)) == clean
print(len(clean))  # 2
```

Đầu ra thứ nhất giữ ID T001 và null, đầu ra thứ hai giữ ngày 2026-01-20. `dict(row)` tạo bản sao, tránh sửa âm thầm dữ liệu gốc đang dùng để đối chiếu. `isoformat()` giúp từ chối dạng ngày rút gọn dù parser có thể chấp nhận; đây là lựa chọn hợp đồng của bài, không phải mọi API đều bắt cùng định dạng.

## Một record CSV có thể chiếm nhiều dòng vật lý

Ví dụ trước chỉ có các ô đơn giản. File xuất từ hệ thống hỗ trợ thường có ghi chú chứa dấu phẩy, xuống dòng hoặc lời khách hàng trong dấu nháy. Với dialect đã chốt là delimiter `,`, quotechar `"`, một trường chứa những ký tự này được quote; dấu nháy kép bên trong được viết thành hai dấu nháy kép. Không dùng `splitlines()` rồi `split(',')`: một dòng vật lý chưa chắc là một ticket, và dấu phẩy trong trường quoted chưa phải ranh giới cột.

Đoạn dưới độc lập với schema ticket năm cột bên trên: đây là file ghi chú hai cột, chưa được đưa qua `normalize`. Lưu thành `read_ticket_notes.py` và chạy bằng Python. `\n` trong chuỗi Python là ký tự xuống dòng thật khi parser nhận dữ liệu.

```python
import csv
import io

raw_notes = 'ticket_id,note\nT1,"a,b\nc and ""quoted"""\n'
reader = csv.DictReader(
    io.StringIO(raw_notes, newline=''),
    delimiter=',', quotechar='"', strict=True,
)
assert reader.fieldnames == ['ticket_id', 'note']
notes = list(reader)
assert len(notes) == 1
assert notes == [{'ticket_id': 'T1', 'note': 'a,b\nc and "quoted"'}]
assert len(raw_notes.splitlines()) == 3  # header + hai dong vat ly

# Ghi lai bang writer cung dialect, khong tu ghep cot bang dau phay.
out = io.StringIO(newline='')
writer = csv.DictWriter(out, fieldnames=['ticket_id', 'note'],
                        delimiter=',', quotechar='"', lineterminator='\n')
writer.writeheader()
writer.writerows(notes)
assert out.getvalue() == raw_notes
print(len(notes), repr(notes[0]['note']))
# 1 'a,b\nc and "quoted"'
```

Khi đọc file thật, thay `io.StringIO(...)` bằng `open('ticket_notes.csv', encoding='utf-8', newline='')` trong `with`. Tham số `newline=''` để module CSV quản lý newline; nó không có nghĩa xóa newline trong nội dung. Nếu nguồn dùng dấu chấm phẩy, phải đổi dialect theo hợp đồng nguồn, không tự xóa dấu phẩy trong ghi chú. Xác định encoding theo nguồn; nếu hợp đồng cho phép UTF-8 có BOM thì cân nhắc `utf-8-sig` thay vì để BOM trở thành một phần tên cột đầu tiên.

`strict=True` bắt một số lỗi cú pháp CSV, không thay kiểm schema. Ví dụ thiếu ô có thể thành `None`, ô thừa có thể được đặt dưới khóa `None`, còn header trùng có thể làm mất giá trị khi chuyển sang dictionary. Kiểm danh sách header, số cột và quy tắc ô thiếu trước khi coi hàng là hợp lệ. Với file nhiều dòng, ghi cả chỉ số record và số dòng vật lý kết thúc (`reader.line_num`) nếu cần truy nguyên; đừng gọi hai số này là cùng một thứ.

Tự kiểm: thay note bằng `hello,world`, rồi bằng hai dòng và một dấu nháy. Mỗi lần phải vẫn đọc một ticket và round-trip giữ nguyên nội dung. Một parser trả hai ticket từ ghi chú hai dòng phải bị đánh dấu sai, dù tổng số dòng đã đếm đúng. Đọc thêm [tài liệu CSV chính thức của Python](https://docs.python.org/3/library/csv.html).

## Tách sạch, lỗi và trùng

Khi chạy cả file, bắt ValueError tại từng hàng và lưu `row_number`, mã lỗi, source version vào danh sách cách ly. Không trả dict rỗng rồi coi là sạch. Không in toàn hàng lỗi nếu dữ liệu có PII. Tách tổng số hàng đọc, số sạch, số cách ly và số trùng để đối soát tổng.

Hai hàng cùng ID nhưng khác nội dung chưa chắc là trùng vô hại: có thể là bản sửa hoặc xung đột. Ghi version và quy tắc chọn trước khi khử trùng. Không giữ hàng cuối chỉ vì nó nằm cuối file nếu chưa có bằng chứng thứ tự đó đáng tin.

## Bài tự làm và đáp án kiểm

Đổi ngày T002 thành 2026-02-31: phải có lỗi, không nhận ngày đó. Xóa khóa due_date: lỗi fields. Đặt due_date rỗng: nhận None. Đặt ticket_id thành số: lỗi ticket_id. Thêm field secret: lỗi fields, không ghi giá trị secret vào log. Sau đó tạo 30 ca theo dự án B1 và ghi expected trước khi chạy.

## Khi nào KHÔNG nên dùng

Không dùng validator nhỏ này cho mọi schema thực tế. Nó không kiểm quyền, tính đúng của nhãn hay quan hệ giữa các bảng. Đọc [chia tập](/library/ai-eng/splits-and-leakage) trước khi dùng dữ liệu sạch để chọn baseline.
