---
title: SQL local từ bảng mẫu đến lỗi join cộng trùng
summary: Tạo bảng, chạy SELECT/JOIN/GROUP BY và đối chiếu kết quả trước Text-to-SQL.
category: Thực hành
level: intermediate
minutes: 95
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

**Chia lượt đọc:** lượt 1 dựng dữ liệu, WHERE/GROUP BY/HAVING và grain; lượt 2 đọc join, các COUNT và EXISTS; lượt 3 đọc kiểu số, timestamp và LIKE; lượt 4 đọc authorizer/ACL trước mốc safety B4. Tổng95 phút, mỗi lượt khoảng20–25 phút đọc, không gồm tự chạy/sửa lỗi. Hai module an toàn mới cần riêng35–55 phút thực hành. Đây là ước lượng chưa đo người học, không phải một lesson25 phút. Giữ các block đầu trên cùng biến db; những block mới ghi “độc lập” tự tạo database riêng. Phần snapshot hai connection ở [SQL minimum](/library/ai-eng/sql-minimum) đọc sau khi đã phân biệt statement và transaction.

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

## Lọc dòng bằng WHERE khác lọc nhóm bằng HAVING

Đọc định nghĩa grain và GROUP BY trong [bài SQL dùng chung của data-eng](/library/data-eng/b1-sql-grain-and-null). Không cần học lại toàn bộ từ đầu; ở đây thêm một counterexample để tự kiểm thời điểm áp điều kiện. Có hai order nhỏ của A, mỗi order không vượt ngưỡng nhưng cộng lại thì vượt. Lọc dòng trước SUM sẽ bỏ dữ liệu cần cho tổng nhóm.

Block sau độc lập với db của lab chính. Hãy dự đoán hai kết quả với ngưỡng 7 trước khi chạy: WHERE chỉ giữ B=9, còn HAVING giữ A=8 và B=9. Không dùng kết quả của một query thay oracle cho query còn lại.

```python
import sqlite3
from contextlib import closing

where_sql = '''SELECT customer_id,SUM(amount) FROM orders
    WHERE amount>? GROUP BY customer_id ORDER BY customer_id'''
having_sql = '''SELECT customer_id,SUM(amount) FROM orders
    GROUP BY customer_id HAVING SUM(amount)>? ORDER BY customer_id'''
with closing(sqlite3.connect(':memory:')) as conn:
    conn.executescript('''CREATE TABLE orders(customer_id TEXT,amount INTEGER);
        INSERT INTO orders VALUES('A',4),('A',4),('B',9),('C',1);''')
    where_rows = conn.execute(where_sql, (7,)).fetchall()
    having_rows = conn.execute(having_sql, (7,)).fetchall()
    assert where_rows == [('B',9)]
    assert having_rows == [('A',8),('B',9)]
    print(where_rows, having_rows)
```

Thử thêm một order C=7: mỗi order của C vẫn không qua WHERE amount>7, nhưng tổng C=8 qua HAVING. Ngưỡng là giá trị bind, còn WHERE/HAVING là cấu trúc query do ứng dụng kiểm soát. Không đưa SUM(amount)>7 vào WHERE của query này; aggregate đó không có cùng cấp với từng order. Mô tả xử lý logic giúp giải thích kết quả, không ép optimizer phải chạy vật lý theo đúng thứ tự câu chữ. Đối chiếu [SELECT/HAVING của SQLite](https://www.sqlite.org/lang_select.html).

## Join đúng cú pháp nhưng sai grain

```sql
SELECT COUNT(*), SUM(t.amount)
FROM tickets t JOIN events e ON e.ticket_id=t.id
WHERE t.customer_id='A';
-- 4,500: T001 bị lặp ba lần, T002 một lần
```

Nếu cần số ticket có event, `COUNT(DISTINCT t.id)` trả 2. Nếu cần tổng tiền của các ticket đó, phải giữ grain ticket trước khi cộng; phép thử và truy vấn đối chiếu nằm ngay phần tiếp theo.

## EXISTS cần nói rõ đang kiểm cho row nào

EXISTS trả lời subquery có ít nhất một hàng hay không. Nó không tự tìm quan hệ chỉ vì hai bảng có cột tên giống nhau. Nếu subquery không tham chiếu row ngoài, câu “có order nào trong toàn bảng không” có thể đúng cho mọi customer. Muốn hỏi từng customer có order không, cần điều kiện tương quan rõ ràng.

Block độc lập sau dùng hai customer P/Q và hai order của Q. Query toàn cục giữ cả P/Q; query có o.customer_id=c.id chỉ giữ Q, một lần dù Q có hai order. Đây là phép kiểm existence, khác join trả mọi cặp khớp. Cách dùng EXISTS để giữ grain còn được giải thích trong bài data-eng đã dẫn ở trên.

```python
import sqlite3
from contextlib import closing

global_exists_sql = '''SELECT c.id FROM customers c
    WHERE EXISTS(SELECT 1 FROM orders o) ORDER BY c.id'''
correlated_exists_sql = '''SELECT c.id FROM customers c
    WHERE EXISTS(SELECT 1 FROM orders o WHERE o.customer_id=c.id)
    ORDER BY c.id'''
with closing(sqlite3.connect(':memory:')) as conn:
    conn.executescript('''CREATE TABLE customers(id TEXT PRIMARY KEY);
        CREATE TABLE orders(id TEXT PRIMARY KEY,customer_id TEXT);
        INSERT INTO customers VALUES('P'),('Q');
        INSERT INTO orders VALUES('O1','Q'),('O2','Q');''')
    assert conn.execute(global_exists_sql).fetchall() == [('P',),('Q',)]
    assert conn.execute(correlated_exists_sql).fetchall() == [('Q',)]
    print('global_and_correlated_exists_checked')
```

Thử orders rỗng: cả hai query rỗng. Thử chỉ có order của X không thuộc customers, hoặc chỉ có customer_id NULL: global vẫn có hàng, correlated không giữ customer nào trong fixture. SELECT 1 không cần lấy mọi cột để biết existence; giá trị 1 ở đó không phải ID của customer. Query đúng correlation cũng không tạo quyền truy cập: nguồn identity và rào chắn tenant vẫn do backend/DB kiểm. Xem [EXISTS và correlated subqueries](https://www.sqlite.org/lang_expr.html).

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

## COUNT theo hàng, key và thuộc tính thiếu dữ liệu

COUNT(*) đếm hàng kết quả; COUNT(column) đếm những giá trị không NULL của column đó. Sau LEFT JOIN, một ticket chưa có event vẫn đóng góp một hàng mở rộng NULL. Ngoài ra, một event thật cũng có thể có thuộc tính kind NULL. Phải tách hai tình huống trước khi diễn giải một số 0 thành “không có event”.

Block độc lập này có X với ba event nhưng chỉ một kind được biết, và Y chưa có event. Key event được khai báo NOT NULL rõ; không giả mọi loại primary key/engine đều cưỡng chế NULL giống nhau. Dự đoán X=(3,3,1), Y=(1,0,0) cho ba count.

```python
import sqlite3
from contextlib import closing

count_sql = '''SELECT t.id,COUNT(*),COUNT(e.id),COUNT(e.kind)
    FROM tickets t LEFT JOIN events e ON e.ticket_id=t.id
    GROUP BY t.id ORDER BY t.id'''
with closing(sqlite3.connect(':memory:')) as conn:
    conn.executescript('''CREATE TABLE tickets(id TEXT PRIMARY KEY);
        CREATE TABLE events(id TEXT PRIMARY KEY NOT NULL,ticket_id TEXT,kind TEXT);
        INSERT INTO tickets VALUES('X'),('Y');
        INSERT INTO events VALUES('E1','X',NULL),('E2','X','opened'),('E3','X',NULL);''')
    assert conn.execute(count_sql).fetchall() == [('X',3,3,1),('Y',1,0,0)]
    conn.execute("INSERT INTO events VALUES('E4','Y',NULL)")
    assert conn.execute(count_sql).fetchall() == [('X',3,3,1),('Y',1,1,0)]
    print('outer_row_key_and_nullable_attribute_counts_checked')
```

Sau thêm E4, kind-count của Y vẫn 0 nhưng key-count là 1: event tồn tại và thiếu kind. Không chữa bằng cách thay mọi NULL thành chuỗi rỗng rồi đếm, vì như vậy đổi nghĩa missing thành một giá trị có mặt. Chọn key-count khi cần số event, báo riêng số event thiếu kind nếu đó là vấn đề chất lượng dữ liệu. Đọc [COUNT của SQLite](https://www.sqlite.org/lang_aggfunc.html); count đúng cũng chưa giải quyết SUM amount bị fanout ở phần trước.

## Chia integer: cast sau không khôi phục phần lẻ

Một công thức gộp có thể đúng định nghĩa nhưng sai do kiểu số. Trong SQLite của bài, nếu cả hai toán hạng của phép chia là integer và không có overflow, kết quả chia là integer, cắt phần lẻ về phía 0. Đổi kết quả đã cắt sang REAL chỉ tạo một số thực từ số nguyên đó. Phải chọn kiểu số trước phép chia theo contract, rồi kiểm mẫu số 0/NULL riêng.

Block độc lập dùng done=3,total=8; tỷ lệ mong muốn là 0.375. Hãy phân biệt cast toàn kết quả với cast tử số. Các số này khác fixture đề nháp; mục tiêu là hiểu phép tính chứ không nhớ đáp án.

```python
import sqlite3
from contextlib import closing

ratio_sql = [
    'SELECT SUM(done)/SUM(total) FROM work',
    'SELECT CAST(SUM(done)/SUM(total) AS REAL) FROM work',
    'SELECT CAST(SUM(done) AS REAL)/SUM(total) FROM work',
]
with closing(sqlite3.connect(':memory:')) as conn:
    conn.executescript('''CREATE TABLE work(done INTEGER,total INTEGER);
        INSERT INTO work VALUES(3,8);''')
    values = [conn.execute(query).fetchone()[0] for query in ratio_sql]
    assert values == [0,0.0,0.375]
    assert [type(value).__name__ for value in values] == ['int','float','float']
    print(values)
```

Thử done=-3,total=8: integer division cho 0 chứ không phải floor thành -1. Thử total=0 hoặc work rỗng: trong SQLite các query này trả NULL, không tự định nghĩa tỷ lệ nghiệp vụ là 0% hoặc 100%. Chốt policy số thiếu và zero denominator, không dùng CAST để che chúng. REAL là số thực hữu hạn độ chính xác; với tiền/precision khác cần kiểu và quy tắc phù hợp môi trường đích. [Biểu thức số của SQLite](https://www.sqlite.org/lang_expr.html) là phạm vi của ví dụ, không khái quát mọi warehouse.

## Timestamp có offset: so TEXT khác so thời điểm

Một chuỗi timestamp hợp lệ có offset đã cho đủ thông tin để so instant, nhưng thứ tự chuỗi chưa chắc là thứ tự instant. Ví dụ dưới có A lúc 10:00 +07:00, tức 03:00 UTC; B lúc 04:00 +00:00, tức 04:00 UTC. Nếu chỉ so phần TEXT BINARY, 04 đứng trước 10 nên B đứng trước A; sau chuyển cùng thước thời điểm thì A trước B.

Block độc lập dùng các time-value hợp lệ được SQLite hỗ trợ. julianday trả thước ngày có phần lẻ; nó không là lời hứa parse mọi định dạng hoặc giữ chính xác mọi timestamp nano-second. Dùng thêm ID để giải hòa khi hai row cùng instant.

```python
import sqlite3
from contextlib import closing

raw_order_sql = 'SELECT id FROM moments ORDER BY ts COLLATE BINARY,id'
instant_order_sql = 'SELECT id FROM moments ORDER BY julianday(ts),id'
utc_sql = 'SELECT id,datetime(ts) FROM moments ORDER BY id'
with closing(sqlite3.connect(':memory:')) as conn:
    conn.executescript('''CREATE TABLE moments(id TEXT PRIMARY KEY,ts TEXT NOT NULL);
        INSERT INTO moments VALUES
        ('A','2026-12-05T10:00:00+07:00'),('B','2026-12-05T04:00:00+00:00');''')
    assert conn.execute(raw_order_sql).fetchall() == [('B',),('A',)]
    assert conn.execute(instant_order_sql).fetchall() == [('A',),('B',)]
    assert conn.execute(utc_sql).fetchall() == [
        ('A','2026-12-05 03:00:00'),('B','2026-12-05 04:00:00')]
    print('lexical_and_instant_order_checked')
```

Thử thêm một row có cùng instant nhưng viết bằng Z, rồi đối chiếu tie theo ID. Thử ts='not-a-timestamp': julianday cho NULL trong fixture, không được âm thầm nhận đó là thời điểm 0 hay “sớm nhất”. Cần reject/quarantine dữ liệu không parse được trước báo cáo. Không bỏ offset hoặc chỉ đổi nhãn thành UTC mà giữ nguyên giờ. Quy tắc ngày nghiệp vụ, vùng có DST và độ chính xác là contract riêng; xem [date/time functions của SQLite](https://www.sqlite.org/lang_datefunc.html).

## LIKE literal-prefix vẫn cần policy sau binding

Binding giữ input ở vị trí giá trị, nhưng LIKE vẫn diễn giải % và _ trong giá trị đó như wildcard. Nếu cần tìm đúng prefix literal fee_15%, phải escape các ký tự từ input rồi mới thêm wildcard suffix do ứng dụng kiểm soát. Chọn ! làm escape char: !! là dấu ! thật, !_ là underscore thật, !% là percent thật. Escape ! trước để không escape lại các dấu ! vừa thêm ở bước sau.

Block độc lập dùng fixture ASCII cùng case, không thử biến SQLite LIKE thành phép so mọi chuỗi Unicode. Pattern đúng là fee!_15!%%: percent cuối do app thêm vẫn là wildcard. Hàm nhận chuỗi, không âm thầm đổi None hoặc object thành text.

```python
import sqlite3
from contextlib import closing

def literal_prefix(value):
    if not isinstance(value, str):
        raise ValueError('prefix_must_be_text')
    return value.replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'

prefix_sql = "SELECT id FROM names WHERE name LIKE ? ESCAPE '!' ORDER BY id"
with closing(sqlite3.connect(':memory:')) as conn:
    conn.executescript('''CREATE TABLE names(id TEXT PRIMARY KEY,name TEXT NOT NULL);
        INSERT INTO names VALUES('A','fee_15%note'),('B','feeX15Ynote'),('C','fee_150note');''')
    pattern = literal_prefix('fee_15%')
    assert pattern == 'fee!_15!%%'
    assert conn.execute(prefix_sql, (pattern,)).fetchall() == [('A',)]
    assert conn.execute(prefix_sql, ('fee_15%%',)).fetchall() == [('A',),('B',),('C',)]
    print('bound_literal_prefix_checked')
```

Thử input chứa chính ! hoặc quote; value vẫn phải được bind, không ghép vào cú pháp. Hai row khác nhau cùng bắt đầu bằng literal prefix đều phải khớp, không chỉ row vừa thêm vào fixture. Nếu không thêm wildcard suffix thì đang kiểm pattern exact, không phải prefix có phần đuôi bất kỳ. Nếu escape toàn pattern sau khi thêm %, bạn có thể vô tình biến wildcard app cần thành literal. Các quy tắc case-fold/collation cần chỉ rõ trong sản phẩm; [LIKE/ESCAPE của SQLite](https://www.sqlite.org/lang_expr.html) không tự thay policy tìm kiếm của bạn.

## Bind giá trị và kiểm kết quả

Trong Python, dùng `db.execute('SELECT id FROM tickets WHERE customer_id=? ORDER BY id', ('A',))`; tham số không được ghép trực tiếp vào SQL. Binding giá trị không cho phép dùng placeholder thay tên bảng tùy ý. Với câu top một, nêu quy tắc hòa bằng `ORDER BY amount DESC, id`.

Rubric phải quyết định so list hay multiset, cách xử lý NULL, kiểu số và tolerance nếu dùng số thực. So kết quả trên fixture phân biệt được lỗi, không chỉ một bảng rỗng. Fixture đã có T003 không event; tự thêm T004 của khách A với amount 100 và không event. Tổng tiền A khi yêu cầu mọi ticket phải thành 400, còn tổng chỉ ticket có event vẫn 300. T004 vẫn có mặt khi yêu cầu LEFT JOIN liệt kê mọi ticket.

## An toàn là bài tiếp theo

Kết nối này có quyền tạo bảng vì đang dựng dữ liệu giả; chưa phải runner cho SQL từ model. Đóng kết nối sau bài. Muốn cho model đề xuất SQL, chuyển sang [runner chỉ đọc](/library/ai-eng/sql-minimum), kiểm quyền và deadline ở backend. Không dùng WHERE tenant do model tự viết làm lớp bảo vệ duy nhất.

## B4: main read-only chưa cấm ATTACH database khác

`mode=ro` áp vào DB được mở, không thu hồi quyền filesystem của process hoặc tự tạo SQL sandbox. Lab độc lập dưới tạo hai DB **giả** trong thư mục tạm. User OS của process đọc được cả hai. Đối chứng đầu mở main read-only vẫn ATTACH rồi đọc aux. Đối chứng sau cài authorizer trước statement: khi action là SQLITE_ATTACH, trả SQLITE_DENY; query SELECT main vẫn chạy. [Python authorizer](https://docs.python.org/3.14/library/sqlite3.html#sqlite3.Connection.set_authorizer) và [action codes SQLite](https://www.sqlite.org/c3ref/c_alter_table.html) mô tả callback này.

```python
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

authorizer_actions = []
def deny_attach(action, arg1, arg2, database_name, trigger):
    authorizer_actions.append(action)
    return sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_ATTACH else sqlite3.SQLITE_OK

with TemporaryDirectory(prefix='course-sql-') as directory:
    main_path, other_path = Path(directory) / 'main.db', Path(directory) / 'other.db'
    with closing(sqlite3.connect(main_path)) as conn:
        conn.execute('CREATE TABLE tickets(id TEXT)')
        conn.execute("INSERT INTO tickets VALUES ('public-demo')")
        conn.commit()
    with closing(sqlite3.connect(other_path)) as conn:
        conn.execute('CREATE TABLE notes(body TEXT)')
        conn.execute("INSERT INTO notes VALUES ('FAKE-AUX-NOTE')")
        conn.commit()
    uri = main_path.as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True, cached_statements=0)) as conn:
        conn.execute('ATTACH DATABASE ? AS aux', (str(other_path),))
        assert conn.execute('SELECT body FROM aux.notes').fetchall() == [('FAKE-AUX-NOTE',)]
    with closing(sqlite3.connect(uri, uri=True, cached_statements=0)) as conn:
        conn.set_authorizer(deny_attach)
        assert conn.execute('SELECT id FROM main.tickets').fetchall() == [('public-demo',)]
        try:
            conn.execute('ATTACH DATABASE ? AS aux', (str(other_path),))
        except sqlite3.DatabaseError:
            pass
        else:
            raise AssertionError('ATTACH_not_denied')
        assert 'aux' not in [row[1] for row in conn.execute('PRAGMA database_list')]
    assert sqlite3.SQLITE_ATTACH in authorizer_actions
assert not main_path.exists() and not other_path.exists()
print('ATTACH_denied_main_SELECT_allowed')
```

Các connection đóng trước khi thư mục tạm được dọn, không dùng DB công việc. Callback chỉ deny ATTACH để cô lập cơ chế; nó vẫn cho các action khác, **không phải authorizer đầy đủ** cho query từ model. Cần quyền DB/OS, schema/table/column/function policy, extension/UDF và resource budget riêng; main ro không chặn tác dụng ngoài của mọi host function. Tắt statement cache ở lab để dễ quan sát callback khi prepare; không dựa vào thay callback muộn như bằng chứng mọi statement đã chuẩn bị đều có policy mới. Self-test: cho SQLITE_OK ở ATTACH sẽ khôi phục đối chứng đọc aux, không sửa prompt nào mà quyền thực thi đã đổi.

## B4: deny chưa rõ không tự thành deny bằng không

Giả sử policy đã chốt: chỉ cấp đọc nếu `allow_flag=1` **và** `deny_flag=0` được xác nhận; NULL là chưa rõ. Đây là contract ACL giả từ nguồn tin cậy, không suy ra mọi hệ RBAC dùng cùng cách kết hợp. Một refactor `COALESCE(deny_flag,0)` có thể làm code trông gọn nhưng biến “chưa rõ deny” thành “xác nhận không deny”. Metadata tin cậy vẫn có thể bị dùng sai bằng query.

```python
from contextlib import closing
import sqlite3

def acl_results(rows):
    with closing(sqlite3.connect(':memory:')) as conn:
        conn.execute('CREATE TABLE acl(id TEXT PRIMARY KEY, allow_flag INTEGER, deny_flag INTEGER)')
        conn.executemany('INSERT INTO acl VALUES (?, ?, ?)', rows)
        strict = [row[0] for row in conn.execute('''SELECT id FROM acl
            WHERE allow_flag=1 AND deny_flag=0 ORDER BY id''')]
        coerced = [row[0] for row in conn.execute('''SELECT id FROM acl
            WHERE allow_flag=1 AND COALESCE(deny_flag,0)=0 ORDER BY id''')]
        unknown = conn.execute('SELECT NULL=0, COALESCE(NULL,0)=0').fetchone()
        return {'strict': strict, 'coerced': coerced, 'unknown': unknown}

rows = [('P', 1, 0), ('Q', 1, 1), ('R', 1, None), ('S', None, 0)]
report = acl_results(rows)
assert report == {'strict': ['P'], 'coerced': ['P', 'R'], 'unknown': (None, 1)}
print(report)
```

Trong WHERE, chỉ biểu thức TRUE cho hàng đi qua; so NULL=0 cho UNKNOWN. Query strict chặn R vì deny chưa rõ, Q vì deny1, S vì allow chưa rõ. Query COALESCE mở thêm R trái contract. Đây khác câu NOT IN/NULL trong [SQL tối thiểu](/library/ai-eng/sql-minimum): không dùng anti-join ở đây, mà kiểm predicate cấp quyền với định nghĩa unknown cụ thể. [SQLite expressions](https://www.sqlite.org/lang_expr.html) mô tả ngữ nghĩa NULL.

Thử thêm hàng allow0/deny0: không được cấp đọc. Thử allow1/deny2: input ngoài contract0/1/NULL không tự thành deny0. Bảng lab cố ý chưa có constraint để thấy điều đó; ingestion thật cần validation/constraint và xử lý dữ liệu sai theo policy. Query không tự xác thực principal, tenant hoặc provenance ACL, cũng chưa điều phối thu hồi quyền/cache. Không sửa NULL thành0 hàng loạt để làm test xanh; chỉ đổi default khi có quyết định policy đúng và dữ liệu nguồn chứng minh được.

## Bài tự làm

Viết năm query cho tổng tiền A, số ticket mở, top amount, số ticket có event và tổng tiền không fanout. Ghi SQL, result set kỳ vọng và kết quả thật. Cố tình bỏ điều kiện join: điểm sản phẩm phải giảm dù parser không báo lỗi. Chỉ nối Text-to-SQL sau khi bạn tự giải thích được từng hàng kết quả.

## Khi nào KHÔNG nên dùng

Không dùng SQLite lab để kết luận về hiệu năng hoặc quyền của warehouse khác. Dialect và cách giới hạn tài nguyên cần đối chiếu môi trường đích; nguyên tắc grain và oracle vẫn tái dùng được.
