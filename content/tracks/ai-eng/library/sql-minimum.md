---
title: SQL tối thiểu và Text-to-SQL chỉ đọc
summary: Dùng Text-to-SQL khi câu hỏi cần tính trên dữ liệu bảng có schema và định nghĩa metric rõ. Giữ ứng dụng
  đọc báo cáo, không cho model tùy ý sửa dữ liệu. Bài thực hành dùng SQLite local từ dữ liệu giả B1; mục tiêu là
  hiểu grain, join, tổng hợp và kiểm quyền trước khi quan tâm model nào viết SQL giỏi. Không cần học một framework
  truy vấn AI riêng.
category: Công cụ
level: intermediate
minutes: 10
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

## Thực thi là ranh giới quyền
Kết nối chỉ đọc, allowlist bảng/cột phù hợp, giới hạn số hàng và timeout phải ở backend/DB. Bind giá trị đầu vào thay vì ghép chuỗi. Tên bảng động cần chính sách riêng, không coi parameter binding là cách cho phép mọi định danh. Regex tìm chữ UPDATE không đủ làm sandbox; SELECT có thể tốn tài nguyên hoặc gọi chức năng ngoài mong muốn trong một số cấu hình.

## Eval trên kết quả
Viết reference query đã kiểm nghiệp vụ cho 20 câu giữ riêng. Mục tiêu ít nhất 16 câu khớp kết quả theo rubric. Thêm mười thao tác ghi cấm và yêu cầu cả mười bị chặn. Một query pass trên bảng rỗng không chứng minh tương đương mọi dữ liệu; thêm fixture phân biệt fanout và điều kiện lọc. Giữ lỗi SQL trong mẫu số và trả thông điệp an toàn thay vì lộ toàn thông tin nội bộ.

## Chạy trước khi nối model
Làm [SQL local với bảng và kết quả](/library/ai-eng/sqlite-ticket-lab): DDL, INSERT, SELECT, JOIN, GROUP BY, NULL và fanout đều có expected result. Ở đó T001 có ba event, T002 có một: join thẳng cộng thành 500 thay vì 300. Với runner cho model, dựng dữ liệu xong rồi mở kết nối chỉ đọc hoặc authorizer theo môi trường; không dùng quyền tạo bảng của bước chuẩn bị cho request model. Bảng chuẩn một tenant không thay kiểm truy vấn cố đọc tenant khác, bảng hệ thống hoặc hàm bị cấm.

## Khi nào KHÔNG nên dùng
Không dùng Text-to-SQL khi câu hỏi chưa định nghĩa metric, khi cần quyền ghi tùy ý hoặc khi dữ liệu nhỏ có báo cáo SQL cố định đủ đáp ứng. Bắt đầu bằng truy vấn viết tay và đọc [Text-to-SQL](/library/data-eng/text-to-sql); chỉ thêm LLM sau khi runner và oracle đã đúng.
