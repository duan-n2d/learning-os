---
title: SQL local từ bảng mẫu đến lỗi join cộng trùng
summary: Tạo bảng, chạy SELECT/JOIN/GROUP BY và đối chiếu kết quả trước Text-to-SQL.
category: Thực hành
level: intermediate
minutes: 30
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

Nếu cần số ticket có event, `COUNT(DISTINCT t.id)` trả 2. Nếu cần tổng tiền của các ticket đó, phải giữ grain ticket trước khi cộng; phép thử và truy vấn đối chiếu nằm ngay phần tiếp theo.

## Hai ticket cùng amount: DISTINCT theo giá trị không thay grain

Chạy tiếp block Python dưới trên biến `db` từ phần dựng dữ liệu. Tạm cho T002 amount bằng 100 như T001 rồi khôi phục trong `finally`, để các bài sau vẫn có dữ liệu gốc. `SUM(DISTINCT amount)` chỉ cộng các giá trị amount khác nhau, không biết hai ticket ID khác nhau cần được tính hai lần.

```python
db.execute("UPDATE tickets SET amount=100 WHERE id='T002'")
try:
    wrong = db.execute('''SELECT SUM(DISTINCT t.amount)
        FROM tickets t JOIN events e ON e.ticket_id=t.id
        WHERE t.customer_id=?''', ('A',)).fetchone()[0]
    correct = db.execute('''SELECT SUM(t.amount) FROM tickets t
        WHERE t.customer_id=? AND EXISTS (
            SELECT 1 FROM events e WHERE e.ticket_id=t.id)''', ('A',)).fetchone()[0]
    assert wrong == 100
    assert correct == 200
    assert db.execute('''SELECT COUNT(DISTINCT t.id)
        FROM tickets t JOIN events e ON e.ticket_id=t.id
        WHERE t.customer_id=?''', ('A',)).fetchone()[0] == 2
    print(wrong, correct)  # 100 200
finally:
    db.execute("UPDATE tickets SET amount=200 WHERE id='T002'")
```

EXISTS chỉ chọn ticket có ít nhất một event, không nhân bản ticket theo số event. Nếu yêu cầu tính cả ticket chưa có event thì bỏ điều kiện EXISTS theo đúng định nghĩa metric, không coi nó là mẹo áp cho mọi tổng. Nếu amount có thể NULL hoặc có nhiều đơn vị tiền, còn phải chốt chính sách tương ứng; fixture chỉ dùng số nguyên cùng đơn vị. SQL khác chuỗi nhưng đúng kết quả ở một fixture vẫn chưa chứng minh tương đương mọi dữ liệu.

## LEFT JOIN: điều kiện trong ON khác lọc sau join

Yêu cầu: liệt kê mọi ticket và chỉ hiện event E1 nếu ticket có event đó. T001 có E1/E2/E3, T002 có E4, T003 chưa có event. Điều kiện chọn E1 nằm trong ON quyết định hàng event nào được ghép; ticket không có event thỏa điều kiện vẫn được giữ bằng hàng mở rộng NULL. Điều kiện trong WHERE được xét sau bước đó và có thể loại hàng NULL vừa được giữ.

```python
on_rows = db.execute('''SELECT t.id, e.id FROM tickets t
    LEFT JOIN events e ON e.ticket_id=t.id AND e.id=?
    ORDER BY t.id''', ('E1',)).fetchall()
where_rows = db.execute('''SELECT t.id, e.id FROM tickets t
    LEFT JOIN events e ON e.ticket_id=t.id
    WHERE e.id=? ORDER BY t.id''', ('E1',)).fetchall()
or_null_rows = db.execute('''SELECT t.id, e.id FROM tickets t
    LEFT JOIN events e ON e.ticket_id=t.id
    WHERE e.id=? OR e.id IS NULL ORDER BY t.id''', ('E1',)).fetchall()
assert on_rows == [('T001', 'E1'), ('T002', None), ('T003', None)]
assert where_rows == [('T001', 'E1')]
assert or_null_rows == [('T001', 'E1'), ('T003', None)]
print(on_rows)
```

Mẹo thêm `OR e.id IS NULL` chưa khôi phục T002: nó đã có hàng ghép với E4 nên không có hàng NULL mở rộng; WHERE loại E4 và không tạo lại một hàng T002 mới. T003 được giữ ở câu thứ ba vì thật sự chưa có event. Dùng cả hai loại ticket trong fixture để phân biệt query sai, thay vì chỉ thử một ticket không có event.

Nếu yêu cầu chỉ lấy ticket có E1 thì WHERE có thể đúng mục tiêu đó; SQL không sai chỉ vì khác cách viết. Với INNER JOIN, một số predicate có thể chuyển vị trí mà giữ kết quả, nhưng không suy điều đó cho mọi LEFT JOIN hoặc mọi biểu thức. Đối chiếu [FROM, outer join và WHERE của SQLite](https://www.sqlite.org/lang_select.html). Đây là mô tả ngữ nghĩa, không khẳng định optimizer vật lý chạy các bước đúng thứ tự minh họa.

## Bind giá trị và kiểm kết quả

Trong Python, dùng `db.execute('SELECT id FROM tickets WHERE customer_id=? ORDER BY id', ('A',))`; tham số không được ghép trực tiếp vào SQL. Binding giá trị không cho phép dùng placeholder thay tên bảng tùy ý. Với câu top một, nêu quy tắc hòa bằng `ORDER BY amount DESC, id`.

Rubric phải quyết định so list hay multiset, cách xử lý NULL, kiểu số và tolerance nếu dùng số thực. So kết quả trên fixture phân biệt được lỗi, không chỉ một bảng rỗng. Fixture đã có T003 không event; tự thêm T004 của khách A với amount 100 và không event. Tổng tiền A khi yêu cầu mọi ticket phải thành 400, còn tổng chỉ ticket có event vẫn 300. T004 vẫn có mặt khi yêu cầu LEFT JOIN liệt kê mọi ticket.

## An toàn là bài tiếp theo

Kết nối này có quyền tạo bảng vì đang dựng dữ liệu giả; chưa phải runner cho SQL từ model. Đóng kết nối sau bài. Muốn cho model đề xuất SQL, chuyển sang [runner chỉ đọc](/library/ai-eng/sql-minimum), kiểm quyền và deadline ở backend. Không dùng WHERE tenant do model tự viết làm lớp bảo vệ duy nhất.

## Bài tự làm

Viết năm query cho tổng tiền A, số ticket mở, top amount, số ticket có event và tổng tiền không fanout. Ghi SQL, result set kỳ vọng và kết quả thật. Cố tình bỏ điều kiện join: điểm sản phẩm phải giảm dù parser không báo lỗi. Chỉ nối Text-to-SQL sau khi bạn tự giải thích được từng hàng kết quả.

## Khi nào KHÔNG nên dùng

Không dùng SQLite lab để kết luận về hiệu năng hoặc quyền của warehouse khác. Dialect và cách giới hạn tài nguyên cần đối chiếu môi trường đích; nguyên tắc grain và oracle vẫn tái dùng được.
