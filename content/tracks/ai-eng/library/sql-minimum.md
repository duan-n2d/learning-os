---
title: SQL tối thiểu và Text-to-SQL chỉ đọc
summary: Chốt grain, hiểu NULL và kiểm kết quả SQL trên dữ liệu giả trước khi cho model đề xuất truy vấn.
category: Công cụ
level: intermediate
minutes: 20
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

## Thực thi là ranh giới quyền
Kết nối chỉ đọc, allowlist bảng/cột phù hợp, giới hạn số hàng và timeout phải ở backend/DB. Bind giá trị đầu vào thay vì ghép chuỗi. Tên bảng động cần chính sách riêng, không coi parameter binding là cách cho phép mọi định danh. Regex tìm chữ UPDATE không đủ làm sandbox; SELECT có thể tốn tài nguyên hoặc gọi chức năng ngoài mong muốn trong một số cấu hình.

## Eval trên kết quả
Viết reference query đã kiểm nghiệp vụ cho 20 câu giữ riêng. Mục tiêu ít nhất 16 câu khớp kết quả theo rubric. Thêm mười thao tác ghi cấm và yêu cầu cả mười bị chặn. Một query pass trên bảng rỗng không chứng minh tương đương mọi dữ liệu; thêm fixture phân biệt fanout và điều kiện lọc. Giữ lỗi SQL trong mẫu số và trả thông điệp an toàn thay vì lộ toàn thông tin nội bộ.

## Chạy trước khi nối model
Làm [SQL local với bảng và kết quả](/library/ai-eng/sqlite-ticket-lab): DDL, INSERT, SELECT, JOIN, GROUP BY, NULL và fanout đều có expected result. Ở đó T001 có ba event, T002 có một: join thẳng cộng thành 500 thay vì 300. Với runner cho model, dựng dữ liệu xong rồi mở kết nối chỉ đọc hoặc authorizer theo môi trường; không dùng quyền tạo bảng của bước chuẩn bị cho request model. Bảng chuẩn một tenant không thay kiểm truy vấn cố đọc tenant khác, bảng hệ thống hoặc hàm bị cấm.

## Khi nào KHÔNG nên dùng
Không dùng Text-to-SQL khi câu hỏi chưa định nghĩa metric, khi cần quyền ghi tùy ý hoặc khi dữ liệu nhỏ có báo cáo SQL cố định đủ đáp ứng. Bắt đầu bằng truy vấn viết tay và đọc [Text-to-SQL](/library/data-eng/text-to-sql); chỉ thêm LLM sau khi runner và oracle đã đúng.
