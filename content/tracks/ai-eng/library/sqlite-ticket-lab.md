---
title: SQL local từ bảng mẫu đến lỗi join cộng trùng
summary: Tạo bảng, chạy SELECT/JOIN/GROUP BY và đối chiếu kết quả trước Text-to-SQL.
category: Thực hành
level: intermediate
minutes: 15
order: 45
concepts:
- data/semantic-layer
- ai/evaluation
- ai/tool-calling
tags:
- b4
- worked-example
---

# Truy vấn ticket trước khi giao cho LLM

Dùng bài này ở đầu B4 nếu mới biết Python. Không cần warehouse hoặc server database. SQLite trong thư viện chuẩn đủ để thấy grain, NULL và join fanout. Lưu code thành `sql_lab.py` rồi chạy `python sql_lab.py` trong repository thực hành. Không dùng database công việc cho bài này.

## Dựng dữ liệu có thể kiểm tay

```python
import sqlite3

db = sqlite3.connect(':memory:')
db.executescript('''
CREATE TABLE customers(id TEXT PRIMARY KEY, tenant TEXT NOT NULL);
CREATE TABLE tickets(
 id TEXT PRIMARY KEY, customer_id TEXT, amount INTEGER, closed_at TEXT,
 FOREIGN KEY(customer_id) REFERENCES customers(id));
CREATE TABLE events(id TEXT PRIMARY KEY, ticket_id TEXT);
INSERT INTO customers VALUES ('A','alpha'),('B','beta');
INSERT INTO tickets VALUES
 ('T001','A',100,'2026-01-02'),
 ('T002','A',200,NULL),
 ('T003','B',900,NULL);
INSERT INTO events VALUES
 ('E1','T001'),('E2','T001'),('E3','T001'),('E4','T002');
''')
assert db.execute('SELECT COUNT(*) FROM tickets').fetchall() == [(3,)]
```

Bảng customers có một hàng mỗi khách; tickets có một hàng mỗi ticket; events có một hàng mỗi sự kiện. T001 có ba event, không phải ba ticket. Khóa ngoại trong DDL diễn đạt quan hệ; ở SQLite muốn cưỡng chế cần bật cấu hình foreign_keys trên kết nối. Không coi việc viết dòng FOREIGN KEY là bằng chứng mọi import đều đã được kiểm.

## Đọc, lọc và tổng hợp

```sql
SELECT id, amount FROM tickets WHERE customer_id='A' ORDER BY id;
-- T001,100 và T002,200
SELECT customer_id, COUNT(*), SUM(amount)
FROM tickets GROUP BY customer_id ORDER BY customer_id;
-- A,2,300 và B,1,900
SELECT id FROM tickets WHERE closed_at IS NULL ORDER BY id;
-- T002 và T003
```

`WHERE` lọc hàng trước tổng hợp; `GROUP BY` tạo nhóm. `ORDER BY` làm thứ tự kết quả rõ, không tự thay đổi số hàng trong nhóm. Câu hỏi “tổng tiền của khách A” có đáp án 300, còn “tổng tiền mọi khách” là 1200; thiếu phạm vi là lỗi nghiệp vụ ngay cả khi SQL chạy được.

## Join đúng cú pháp nhưng sai grain

```sql
SELECT COUNT(*), SUM(t.amount)
FROM tickets t JOIN events e ON e.ticket_id=t.id
WHERE t.customer_id='A';
-- 4,500: T001 bị lặp ba lần, T002 một lần
```

Nếu cần số ticket có event, `COUNT(DISTINCT t.id)` trả 2. Nếu cần tổng amount của hai ticket đó, đừng dùng SUM(DISTINCT amount) như mẹo tổng quát: hai ticket khác nhau có thể cùng amount. Chọn tập ticket ID riêng hoặc tổng hợp event theo ticket trước join, rồi sum amount ở grain ticket. Tự đổi amount T002 thành 100 để thấy vì sao SUM(DISTINCT) làm mất tiền hợp lệ.

## Bind giá trị và kiểm kết quả

Trong Python, dùng `db.execute('SELECT id FROM tickets WHERE customer_id=? ORDER BY id', ('A',))`; tham số không được ghép trực tiếp vào SQL. Binding giá trị không cho phép dùng placeholder thay tên bảng tùy ý. Với câu top một, nêu quy tắc hòa bằng `ORDER BY amount DESC, id`.

Rubric phải quyết định so list hay multiset, cách xử lý NULL, kiểu số và tolerance nếu dùng số thực. So kết quả trên fixture phân biệt được lỗi, không chỉ một bảng rỗng. Thêm một ticket không có event để kiểm khác biệt INNER JOIN với LEFT JOIN; expected là ticket vẫn có mặt khi yêu cầu liệt kê mọi ticket.

## An toàn là bài tiếp theo

Kết nối này có quyền tạo bảng vì đang dựng dữ liệu giả; chưa phải runner cho SQL từ model. Đóng kết nối sau bài. Muốn cho model đề xuất SQL, chuyển sang [runner chỉ đọc](/library/ai-eng/sql-minimum), kiểm quyền và deadline ở backend. Không dùng WHERE tenant do model tự viết làm lớp bảo vệ duy nhất.

## Bài tự làm

Viết năm query cho tổng tiền A, số ticket mở, top amount, số ticket có event và tổng tiền không fanout. Ghi SQL, result set kỳ vọng và kết quả thật. Cố tình bỏ điều kiện join: điểm sản phẩm phải giảm dù parser không báo lỗi. Chỉ nối Text-to-SQL sau khi bạn tự giải thích được từng hàng kết quả.

## Khi nào KHÔNG nên dùng

Không dùng SQLite lab để kết luận về hiệu năng hoặc quyền của warehouse khác. Dialect và cách giới hạn tài nguyên cần đối chiếu môi trường đích; nguyên tắc grain và oracle vẫn tái dùng được.
