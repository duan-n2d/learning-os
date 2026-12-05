---
title: Hợp đồng kết quả SQL — mã chuỗi và số lần lặp
summary: Chạy SQLite để thấy binding không quyết định ý nghĩa mã, rồi dùng Counter phát hiện kết quả sai dù số hàng và tập giá trị giống nhau.
category: Thực hành
level: intermediate
minutes: 35
order: 46
concepts:
- ai/text-to-sql
- ai/evaluation
- data/semantic-layer
tags:
- b4
- worked-example
---

# Query chạy được chưa đủ để kết quả đúng

Đầu vào: đã chạy SELECT, JOIN và parameter binding trong [lab ticket](/library/ai-eng/sqlite-ticket-lab), biết Python tuple, list và vòng lặp. Không cần LLM, SDK, warehouse hoặc database công việc. Chỉ dùng sqlite3, collections và contextlib trong Python chuẩn. Hai block Python dưới độc lập, mỗi block tạo database trong bộ nhớ rồi đóng.

Chia hai phiên học 25 phút: phiên đầu đọc/giải thích mã chuỗi; phiên sau đọc/giải thích result bag. Tổng đọc ước lượng 35 phút nằm trong hai phiên đó; thời gian còn lại dành tự giải thích. Chạy, sửa fixture và ghi báo cáo cần riêng khoảng 35–50 phút thực hành. Không cộng 35 phút đọc thêm lần nữa vào 50 phút path.

## Mã nghiệp vụ là chuỗi: affinity khác CAST

Giả sử hệ thống quản lý ba hồ sơ A/B/C, có mã lần lượt "01", "1", "001". Hợp đồng nghiệp vụ coi đó là ba mã khác nhau; không tự cắt số 0 đầu. Bảng này khai báo cột code TEXT COLLATE BINARY NOT NULL. Không suy kết quả sau cho mọi engine, collation hoặc kiểu cột khác.

Trong phép so sánh code = ? của fixture, cột có TEXT affinity còn parameter không mang column affinity; SQLite áp TEXT affinity lên toán hạng parameter. Parameter số nguyên 1 được so dưới dạng text "1" và chỉ khớp B. Parameter chuỗi "01" giữ chuỗi đó và khớp A. Parameter số thực 1.0 trong fixture thành text "1.0", không khớp mã nào. Đây là hành vi SQLite trong phép so sánh đã chỉ rõ, không phải quy tắc “mọi số bằng mọi chuỗi giống số”. Phép so literal '1' = 1 không có cột TEXT làm căn cứ áp affinity và cho kết quả false.

CAST(code AS INTEGER) chủ động đổi biểu thức mã sang số: ba mã trên đều thành 1. Query đó chạy được và parameter vẫn được bind an toàn về cú pháp, nhưng sai hợp đồng identity nếu cần tìm chính xác một mã chuỗi. Ép str() ở client sau khi đã mất số 0 cũng không khôi phục được mã gốc.

| Truy vấn và parameter | ID khớp | Ý nghĩa |
|---|---|---|
| code = ?, integer 1 | B | TEXT affinity áp cho parameter |
| code = ?, text "01" | A | So mã chuỗi chính xác theo fixture |
| CAST(code AS INTEGER) = ?, integer 1 | A, B, C | Cố ý gộp các mã về cùng số |
| code = ?, real 1.0 | Không có | Không được suy mọi dạng số bind đều giống nhau |

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(':memory:')) as db:
    db.executescript('''
        CREATE TABLE codes(
            id TEXT PRIMARY KEY,
            code TEXT COLLATE BINARY NOT NULL);
        INSERT INTO codes VALUES('A','01'),('B','1'),('C','001');
    ''')
    exact_sql = 'SELECT id FROM codes WHERE code=? ORDER BY id'
    numeric_sql = '''SELECT id FROM codes
        WHERE CAST(code AS INTEGER)=? ORDER BY id'''

    def ids(sql, value):
        return [row[0] for row in db.execute(sql, (value,)).fetchall()]

    assert ids(exact_sql, 1) == ['B']
    assert ids(exact_sql, '01') == ['A']
    assert ids(numeric_sql, 1) == ['A', 'B', 'C']
    assert ids(exact_sql, 1.0) == []
    assert db.execute("SELECT '1'=1").fetchone()[0] == 0
    assert db.execute('SELECT code,typeof(code) FROM codes ORDER BY id').fetchall() == [
        ('01','text'), ('1','text'), ('001','text')]

    # CAST is conversion, not validation of an identifier.
    db.execute('INSERT INTO codes VALUES(?,?)', ('D', '1x'))
    assert ids(exact_sql, '1x') == ['D']
    assert ids(numeric_sql, 1) == ['A', 'B', 'C', 'D']
    print('identity_and_affinity_checked')
```

Mã "1x" cho thấy CAST không phải bộ kiểm định “mã phải là số nguyên hợp lệ”: ở đây ép về INTEGER lấy phần số đầu và khớp 1. Khi nghiệp vụ thật cần số, phải định nghĩa/validate định dạng và phạm vi trước; khi cần mã chuỗi, giữ chuỗi từ ingress và không đổi ý nghĩa chỉ để query dễ khớp. Không dùng phép kiểm này thay authorization hoặc phòng SQL injection.

Tự sửa fixture: thêm mã "0001" rồi dự đoán kết quả hai query với parameter "0001" và integer 1. Ghi cả DDL, SQL, kiểu parameter, ID kỳ vọng và phiên bản SQLite (sqlite3.sqlite_version). Đừng chỉ lưu câu SQL. Đối chiếu [SQLite: affinity và chuyển kiểu trước so sánh](https://www.sqlite.org/datatype3.html#type_conversions_prior_to_comparison) và [CAST expressions](https://www.sqlite.org/lang_expr.html#cast_expressions).

## Result bag: cùng tập và số hàng vẫn có thể sai

Yêu cầu báo cáo: một hàng (region, status) cho **mỗi ticket**, không yêu cầu ticket có event, không yêu cầu thứ tự. T1/T2 cùng east/open; T3 là west/closed. Event có một hàng cho T1, hai hàng cho T3 và không có hàng cho T2. Nếu join thẳng vào event, báo cáo mất T2 và lặp T3. Số hàng vẫn bằng 3, còn tập giá trị phân biệt vẫn bằng nhau.

| Kết quả | east/open | west/closed | Tổng hàng |
|---|---|---|---|
| Gold: mỗi ticket một hàng | 2 lần | 1 lần | 3 |
| Query join sai | 1 lần | 2 lần | 3 |

**Bag/multiset** là tập có giữ số lần xuất hiện. Counter ánh xạ một row key tới số lần xuất hiện; phép trừ Counter dưới đây giữ các phần chênh dương để tìm hàng thiếu/thừa. Tập set làm mất multiplicity, còn list equality coi thứ tự là có nghĩa. Phép chấm phải chọn theo yêu cầu, không theo cách dễ làm điểm cao.

Hợp đồng ví dụ này hẹp: kết quả là list các tuple hai cột; region là Python str, status là str hoặc None; giữ nguyên hoa/thường, khoảng trắng và NULL; không so số thực hoặc chuyển kiểu ngầm. None ở đây biểu diễn SQL NULL trong kết quả Python, không phải biểu thức NULL = NULL của SQL. Muốn có schema khác phải chốt normalizer riêng trước, không dùng helper này làm bộ chấm mọi SQL.

```python
import sqlite3
from collections import Counter
from contextlib import closing

def result_bag(rows):
    checked = []
    for row in rows:
        if (type(row) is not tuple or len(row) != 2
                or type(row[0]) is not str
                or (row[1] is not None and type(row[1]) is not str)):
            raise ValueError('Expected tuple[str, str-or-None]')
        checked.append(row)
    return Counter(checked)

def differences(gold_rows, actual_rows):
    gold, actual = result_bag(gold_rows), result_bag(actual_rows)
    return gold - actual, actual - gold

with closing(sqlite3.connect(':memory:')) as db:
    db.executescript('''
        CREATE TABLE tickets(id TEXT PRIMARY KEY,region TEXT,status TEXT);
        CREATE TABLE events(id TEXT PRIMARY KEY,ticket_id TEXT);
        INSERT INTO tickets VALUES
            ('T1','east','open'),('T2','east','open'),('T3','west','closed');
        INSERT INTO events VALUES('E1','T1'),('E2','T3'),('E3','T3');
    ''')
    gold = db.execute('SELECT region,status FROM tickets ORDER BY id').fetchall()
    wrong = db.execute('''SELECT t.region,t.status FROM tickets t
        JOIN events e ON e.ticket_id=t.id ORDER BY e.id''').fetchall()
    assert len(gold) == len(wrong) == 3 and set(gold) == set(wrong)
    missing, extra = differences(gold, wrong)
    assert missing == Counter({('east','open'): 1})
    assert extra == Counter({('west','closed'): 1})
    assert result_bag(gold) == result_bag(list(reversed(gold)))
    assert result_bag([]) == Counter()
    assert result_bag([('east',None)]) != result_bag([('east','')])
    print('missing', dict(missing), 'extra', dict(extra))
```

Query join sai vì yêu cầu đầu bài, không phải vì JOIN luôn sai. Cách sửa fixture này là đọc tickets trực tiếp; nếu bài khác chỉ cần ticket có event, phải xác định lại gold theo yêu cầu đó. Thêm DISTINCT vào query sai ở đây chỉ còn hai hàng và tiếp tục làm mất một east/open hợp lệ. Không được sửa oracle để chấp nhận dự đoán.

Counter phát hiện khác biệt **output theo hai cột đã chọn**, chưa biết ticket ID nào sai nếu nhiều ticket có cùng tuple. Báo cáo chẩn đoán có thể giữ lineage/ID ở test harness được phép, nhưng không tự thêm cột bí mật vào output nghiệp vụ. Khớp một fixture chưa chứng minh hai query tương đương mọi dữ liệu. Khi yêu cầu thứ tự/top-k có tie-break, dùng kiểm thứ tự riêng; khi có tiền/số thực, chốt kiểu và sai số riêng. Xem [Python Counter](https://docs.python.org/3/library/collections.html#collections.Counter); tham khảo [SQL minimum](/library/ai-eng/sql-minimum) về NULL, snapshot và các cổng thực thi độc lập.

## Nộp gì và khi kẹt nên làm gì

Nộp hai file chạy độc lập cùng một bảng expected/actual: (1) ba mã gốc và mã thêm; (2) kiểu parameter của từng query; (3) hai bag theo counts; (4) thiếu/thừa đúng một east/open và một west/closed; (5) đảo thứ tự vẫn đạt, NULL khác chuỗi rỗng; (6) một trường hợp helper từ chối sai schema. Không ghi “SQL an toàn” chỉ vì các ca ngữ nghĩa đạt.

Nếu mã khớp sai, in typeof(code) và kiểm DDL/parameter trước khi thêm CAST. Nếu bag sai, viết counts từng tuple ra giấy trước khi code. Nếu chỉ còn hai hàng sau DISTINCT, quay lại yêu cầu “mỗi ticket” và grain. Chưa gọi model hoặc runner production; giới hạn quyền, timeout và chất lượng dữ liệu vẫn phải kiểm riêng.
