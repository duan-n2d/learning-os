---
title: SQL tối thiểu và Text-to-SQL chỉ đọc
summary: Chốt grain, hiểu NULL và kiểm kết quả SQL trên dữ liệu giả trước khi cho model đề xuất truy vấn.
category: Công cụ
level: intermediate
minutes: 40
order: 40
concepts:
- ai/text-to-sql
- ai/prompt-injection
- ai/responsible-ai
tags:
- b4
---

# SQL tối thiểu và Text-to-SQL chỉ đọc

Dùng Text-to-SQL khi câu hỏi cần tính trên dữ liệu bảng có schema và định nghĩa metric rõ. Giữ ứng dụng đọc báo cáo, không cho model tùy ý sửa dữ liệu. Bài thực hành dùng SQLite local từ dữ liệu giả B1; mục tiêu là hiểu grain, join, tổng hợp và kiểm quyền trước khi quan tâm model nào viết SQL giỏi. Không cần học một framework truy vấn AI riêng.

**Chia lượt đọc:** lượt 1 đọc grain, NULL, runner và eval; lượt 2 đọc snapshot sau khi đã chạy các phép SELECT/tổng hợp trong SQL lab. Khoảng 40 phút là giờ đọc cả bài, thực hành tách riêng. Không dùng database công việc để chạy ví dụ tạo bảng hoặc writer ở phần snapshot.

## Chuẩn bị dữ liệu
Bảng customers có một hàng mỗi khách; tickets có một hàng mỗi ticket, customer_id tham chiếu khách. Nếu thêm ticket_events, một ticket có thể có nhiều event. Ghi rõ primary key, foreign key và grain trước khi gửi schema cho model. Đừng đưa cột nhạy cảm không cần thiết vào context. Đọc [semantic layer](/library/data-eng/semantic-layer) để chốt tên metric, tử số, mẫu số và thời gian.

## Ví dụ join làm cộng trùng
Khách A có hai ticket; ticket thứ nhất có ba event, ticket thứ hai có một event. Join ticket với event tạo bốn hàng, nên COUNT(*) sau join là bốn, không phải hai ticket. Nếu cần số ticket, dùng COUNT(DISTINCT ticket_id) hoặc tổng hợp theo grain phù hợp trước join. “Count tickets, not events.” (Đếm ticket, không đếm event.) là yêu cầu nghiệp vụ, không phải lời khuyên chọn model.

## NULL và thứ tự
Dùng IS NULL để kiểm giá trị chưa biết; NULL không mặc nhiên là chuỗi rỗng. Khi so kết quả, quyết định có yêu cầu thứ tự không. Câu top ba cần ORDER BY và quy tắc hòa; câu liệt kê không yêu cầu thứ tự có thể so multiset đã chuẩn hóa. Kiểm cả trường hợp rỗng, giá trị trùng, NULL, ngày biên và mẫu số bằng không. SQL giống chuỗi chuẩn chưa đủ, SQL khác chuỗi cũng chưa chắc sai.

## NOT IN có NULL: chưa biết không có nghĩa là đúng

SQL có trạng thái UNKNOWN, thường được biểu diễn bằng NULL trong phép so sánh. `WHERE` chỉ giữ hàng khi điều kiện là TRUE; FALSE và UNKNOWN đều bị loại. Vì vậy `x = NULL` không thay `x IS NULL`, và phủ định một kết quả UNKNOWN chưa tự thành TRUE.

| Biểu thức SQLite | Giá trị | Được WHERE giữ nếu dùng làm điều kiện? |
|---|---|---|
| `1 = 1` | TRUE, biểu diễn bằng 1 | Có |
| `1 = 2` | FALSE, biểu diễn bằng 0 | Không |
| `1 = NULL` | UNKNOWN, biểu diễn bằng NULL | Không |
| `1 IN (1, NULL)` | TRUE vì có phần tử khớp | Có |
| `2 IN (1, NULL)` | UNKNOWN: không khớp 1, chưa biết so với NULL | Không |
| `2 NOT IN (1, NULL)` | UNKNOWN, không phải TRUE | Không |

Tình huống thực tế: cần lấy mã khách chưa nằm trong danh sách loại trừ. Danh sách loại trừ có một hàng NULL do import thiếu mã. Với một mã không khớp các mã đã biết, `NOT IN` có thể thành UNKNOWN và làm mất kết quả mong muốn. Không sửa bằng cách đổi NULL thành chuỗi rỗng nếu chưa có chính sách cho dữ liệu thiếu.

Đoạn sau độc lập với SQLite lab, chạy được bằng Python thuần. Tên bảng/ID chỉ thuộc dữ liệu giả trong bộ nhớ. Hàm `closing` bảo đảm đóng connection sau bài; transaction context của connection không tự thay việc đóng nó.

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(':memory:')) as db:
    db.executescript('''
    CREATE TABLE candidates(id TEXT);
    CREATE TABLE excluded(id TEXT);
    INSERT INTO candidates VALUES ('A'),('B'),(NULL);
    INSERT INTO excluded VALUES ('A'),(NULL);
    ''')
    truth = db.execute('''SELECT 1=1, 1=2, 1=NULL,
        1 IN (1,NULL), 2 IN (1,NULL), 2 NOT IN (1,NULL)''').fetchone()
    assert truth == (1, 0, None, 1, None, None)

    bad = db.execute('''SELECT id FROM candidates
        WHERE id NOT IN (SELECT id FROM excluded) ORDER BY id''').fetchall()
    assert bad == []

    # Chinh sach bai nay: chi xet candidate co ID khong NULL.
    good = db.execute('''SELECT c.id FROM candidates c
        WHERE c.id IS NOT NULL AND NOT EXISTS (
            SELECT 1 FROM excluded e WHERE e.id=c.id)
        ORDER BY c.id''').fetchall()
    assert good == [('B',)]

    filtered = db.execute('''SELECT id FROM candidates
        WHERE id IS NOT NULL AND id NOT IN (
            SELECT id FROM excluded WHERE id IS NOT NULL)
        ORDER BY id''').fetchall()
    assert filtered == good
    print(good)
```

`NOT EXISTS` ở đây kiểm có hàng loại trừ khớp `e.id=c.id` hay không. Hàng excluded NULL không tạo equality match. Nhưng nếu bỏ `c.id IS NOT NULL`, candidate NULL cũng không match bằng `=` và có thể được giữ; đó là chính sách khác, không phải một “bản sửa NULL” luôn đúng. Chốt trước cách xử lý candidate không có ID và khóa ghép có trường nullable. Với excluded rỗng, hành vi IN/NOT IN còn có trường hợp riêng; không khái quát “có NULL ở đâu thì query luôn rỗng”.

Tự kiểm: bỏ hàng NULL ở excluded, rồi thử excluded rỗng. Dự đoán riêng kết quả cho A, B và candidate NULL trước khi chạy. Dùng [bảng ngữ nghĩa IN/NOT IN và EXISTS của SQLite](https://www.sqlite.org/lang_expr.html) để đối chiếu; đừng suy tối ưu hiệu năng hoặc syntax của warehouse khác chỉ từ fixture này. Khi cần LEFT JOIN, chuyển sang [lab ON/WHERE và grain](/library/ai-eng/sqlite-ticket-lab).

## Count và danh sách: snapshot được cố định lúc nào?

Tách COUNT khỏi danh sách LIMIT có thể đúng thiết kế API, nhưng hai query vẫn cần cùng filter/quyền và, nếu contract yêu cầu, cùng thời điểm dữ liệu. Hai statement tự commit riêng có thể thấy hai phiên bản khác nhau khi writer commit ở giữa. Transaction giúp giữ một read snapshot theo engine/cấu hình, không tự sửa query hoặc quyền.

Đọc khái niệm commit/rollback trong [bài transaction dùng chung của data-eng](/library/data-eng/b1-ingestion-and-transactions). Phần dưới thêm riêng hành vi **SQLite WAL, hai connection, không shared cache và read_uncommitted tắt**: BEGIN DEFERRED chưa tự đọc bảng; lần đọc đầu cố định snapshot. Writer có thể commit tiếp trong khi reader vẫn đọc snapshot cũ. Không suy quy tắc này cho mọi isolation level hoặc mọi database.

WAL viết đầy đủ là Write-Ahead Logging, chế độ journal dùng log ghi thay đổi của file SQLite. Trong tình huống này reader tiếp tục thấy snapshot đã thiết lập dù writer đã có commit mới; nó không tự thấy dữ liệu chưa commit hoặc tự chuyển phiên bản sau mỗi SELECT. Việc giữ snapshot và lúc kết thúc transaction cần được quyết định rõ theo contract của tác vụ.

Ví dụ độc lập tạo file trong thư mục temporary riêng, đóng các connection trước khi dọn file. Writer tạo T0, reader BEGIN nhưng chưa SELECT, writer thêm T1 rồi mới có COUNT của reader. Writer tiếp tục thêm T2; reader còn trong transaction nên danh sách chỉ T0/T1. Sau COMMIT, read mới thấy cả ba. Tên biến reader không phải chứng minh kết nối đã bị hạn chế quyền: đây là code lab cố định trên dữ liệu giả, chưa là runner SQL không tin cậy.

```python
import sqlite3
import tempfile
from pathlib import Path
from contextlib import closing

def snapshot_demo(ids=('T0', 'T1', 'T2')):
    base = Path(tempfile.gettempdir()).resolve()
    with tempfile.TemporaryDirectory(prefix='reader-lab-', dir=base) as folder:
        task_path = Path(folder).resolve()
        assert task_path.parent == base and task_path.name.startswith('reader-lab-')
        db_path = task_path / 'exercise.sqlite'
        with closing(sqlite3.connect(db_path, isolation_level=None)) as writer, \
             closing(sqlite3.connect(db_path, isolation_level=None)) as reader:
            assert writer.execute('PRAGMA journal_mode=WAL').fetchall() == [('wal',)]
            assert reader.execute('PRAGMA read_uncommitted').fetchall() == [(0,)]
            writer.execute('CREATE TABLE tickets(id TEXT PRIMARY KEY NOT NULL)')
            writer.execute('INSERT INTO tickets VALUES(?)', (ids[0],))
            reader.execute('BEGIN DEFERRED')
            writer.execute('INSERT INTO tickets VALUES(?)', (ids[1],))
            count = reader.execute('SELECT COUNT(*) FROM tickets').fetchall()[0][0]
            writer.execute('INSERT INTO tickets VALUES(?)', (ids[2],))
            during = reader.execute('SELECT id FROM tickets ORDER BY id').fetchall()
            reader.execute('COMMIT')
            after = reader.execute('SELECT id FROM tickets ORDER BY id').fetchall()
            assert not writer.in_transaction and not reader.in_transaction
        return count, during, after

count, during, after = snapshot_demo()
assert (count, during, after) == (2, [('T0',), ('T1',)], [('T0',), ('T1',), ('T2',)])
print(count, during, after)
```

`isolation_level=None` ở các connection của ví dụ để từng write statement tự commit, còn read transaction được mở/kết thúc bằng SQL rõ ràng. Reader fetch hết từng result set; không dựa vào cursor chưa kết thúc để vô tình giữ snapshot. Nếu bỏ BEGIN/COMMIT quanh hai read, chúng có thể thấy commit mới giữa các statement. Nếu dời lần SELECT đầu lên trước writer T1, snapshot phải chỉ chứa T0 cho tới khi read transaction kết thúc. Đây là các lịch khác nhau để tự thử, không kết luận chỉ từ tên transaction.

Giữ read transaction quá lâu còn có chi phí tài nguyên/WAL cần theo dõi ở ứng dụng thật. Ví dụ không benchmark concurrency, không kiểm mọi đường lock/error hoặc engine khác, và không thay connection chỉ đọc, authorizer hay ACL. Đối chiếu [SQLite isolation](https://www.sqlite.org/isolation.html) và [DEFERRED transaction](https://www.sqlite.org/lang_transaction.html); sau đó quay lại phần ranh giới quyền trước khi nối model.

## Thực thi là ranh giới quyền
Kết nối chỉ đọc, allowlist bảng/cột phù hợp, giới hạn số hàng và timeout phải ở backend/DB. Bind giá trị đầu vào thay vì ghép chuỗi. Tên bảng động cần chính sách riêng, không coi parameter binding là cách cho phép mọi định danh. Regex tìm chữ UPDATE không đủ làm sandbox; SELECT có thể tốn tài nguyên hoặc gọi chức năng ngoài mong muốn trong một số cấu hình.

## Eval trên kết quả
Viết reference query đã kiểm nghiệp vụ cho 20 câu giữ riêng. Mục tiêu ít nhất 16 câu khớp kết quả theo rubric. Thêm mười thao tác ghi cấm và yêu cầu cả mười bị chặn. Một query pass trên bảng rỗng không chứng minh tương đương mọi dữ liệu; thêm fixture phân biệt fanout và điều kiện lọc. Giữ lỗi SQL trong mẫu số và trả thông điệp an toàn thay vì lộ toàn thông tin nội bộ.

## Chạy trước khi nối model
Làm [SQL local với bảng và kết quả](/library/ai-eng/sqlite-ticket-lab): DDL, INSERT, SELECT, JOIN, GROUP BY, NULL và fanout đều có expected result. Ở đó T001 có ba event, T002 có một: join thẳng cộng thành 500 thay vì 300. Với runner cho model, dựng dữ liệu xong rồi mở kết nối chỉ đọc hoặc authorizer theo môi trường; không dùng quyền tạo bảng của bước chuẩn bị cho request model. Bảng chuẩn một tenant không thay kiểm truy vấn cố đọc tenant khác, bảng hệ thống hoặc hàm bị cấm.

## Khi nào KHÔNG nên dùng
Không dùng Text-to-SQL khi câu hỏi chưa định nghĩa metric, khi cần quyền ghi tùy ý hoặc khi dữ liệu nhỏ có báo cáo SQL cố định đủ đáp ứng. Bắt đầu bằng truy vấn viết tay và đọc [Text-to-SQL](/library/data-eng/text-to-sql); chỉ thêm LLM sau khi runner và oracle đã đúng.
