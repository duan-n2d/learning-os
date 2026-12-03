---
title: Ingest, quyền và độ mới của RAG
summary: Dùng bài này khi RAG cần phản ánh tài liệu thay đổi và chỉ phục vụ nguồn người dùng được phép đọc. Một
  demo tĩnh có thể trả lời đúng dù ingest chưa có thiết kế vòng đời. Khi tài liệu được sửa, xóa hoặc đổi quyền,
  index và cache cũ có thể tiếp tục phục vụ thông tin sai. Cần quản lý các dữ liệu dẫn xuất với cùng mức nghiêm
  túc như nguồn gốc.
category: Khái niệm
level: intermediate
minutes: 10
order: 30
concepts:
- ai/rag
- ai/vector-search
tags:
- b3
---

# Ingest, quyền và độ mới của RAG

Dùng bài này khi RAG cần phản ánh tài liệu thay đổi và chỉ phục vụ nguồn người dùng được phép đọc. Một demo tĩnh có thể trả lời đúng dù ingest chưa có thiết kế vòng đời. Khi tài liệu được sửa, xóa hoặc đổi quyền, index và cache cũ có thể tiếp tục phục vụ thông tin sai. Cần quản lý các dữ liệu dẫn xuất với cùng mức nghiêm túc như nguồn gốc.

## Định danh và manifest
Mỗi nguồn có source_id ổn định, version nội dung, content hash và quyền lấy từ hệ thống tin cậy. Chunk có ID gắn phiên bản và vị trí phù hợp cách chia. Manifest liệt kê nguồn nào nạp thành công, bị cách ly hoặc đã xóa. Không hash chỉ tên file vì nội dung có thể đổi mà tên giữ nguyên. Không tạo ID ngẫu nhiên mỗi lần nạp nếu muốn đối soát và khử trùng ổn định.

## Quyền không đến từ văn bản
Một tài liệu ghi chữ public trong body không được tự nâng quyền. Backend xây bộ lọc theo danh tính và chính sách, áp cho mọi đường tìm kiếm và cache. Thử cùng một câu hỏi với hai tenant, rồi thu hồi quyền để kiểm kết quả cũ không còn được phục vụ. Cache key chỉ có câu hỏi là thiếu nếu câu trả lời phụ thuộc người dùng. Tool và log cũng phải giữ cùng phạm vi quyền.

## Cập nhật và xóa
Thay một tài liệu từ version 1 sang 2, nạp chunk mới và loại bản cũ theo quy tắc đã định. Khi đổi model embedding, query và document phải thuộc không gian tương thích theo hợp đồng model; hai encoder/nhánh có thể khác nhau nhưng được thiết kế đi cùng. Không trộn vector tùy ý chỉ vì cùng số chiều. Với xóa nguồn, lan truyền tombstone tới index, cache và nơi dẫn xuất cần quản lý. Kiểm bằng truy vấn sau cập nhật, không chỉ nhìn thư mục nguồn đã mất file.

## Đo hai tầng
Với 20 câu có nguồn chuẩn, hit@5 là phần câu có ít nhất một nguồn đúng trong top năm. Nếu 16 câu có hit thì tỷ lệ là 16/20=0.8. Đây không phải recall đủ mọi tài liệu cần cho câu nhiều nguồn. Chấm generation riêng theo tính đúng và trích dẫn hỗ trợ từng khẳng định. Thêm năm câu không có đáp án để kiểm từ chối, không tính chúng vào mẫu số hit có nguồn.

## Bài thực hành
So hai cách chunk trên cùng snapshot và cùng câu hỏi. Lưu top-k, source version, đầu ra và latency cho từng ca. Tạo ba thay đổi: sửa số tiền trong nguồn, xóa nguồn, thu hồi ACL. Với mỗi thay đổi, viết expected behavior rồi chạy pipeline cập nhật. Nếu câu trả lời sai, xác định nguồn chưa nạp, chunk không tìm thấy hay generation thêm khẳng định không được hỗ trợ.

## Ví dụ trước và sau cập nhật
Manifest ban đầu ghi source=refund, version=1, hash=h1, tenant=A, chunks=[r1-1]. Nội dung nói 14 ngày. Version 2 đổi thành 7 ngày, hash=h2 và chunks=[r2-1]. Sau chuyển, query tenant A chỉ nhận r2-1; tenant B không nhận cả hai. Tombstone refund phải làm retrieval và response cache ngừng phục vụ nguồn này. Nếu nguồn đổi ACL nhưng text không đổi, h1 vẫn giống nhau: cập nhật chỉ dựa content hash sẽ bỏ sót thu hồi quyền. Vì vậy theo dõi policy version riêng và kiểm truy vấn sau thay đổi. Thực hành [top-k có số cụ thể](/library/ai-eng/retrieval-worked-example) trước khi chạy vòng đời này.

## Khi nào KHÔNG nên dùng
Không thêm vector DB chuyên dụng chỉ để làm demo trông giống production. Với kho nhỏ, một baseline local dễ kiểm có thể đủ để học nguyên lý. Không dùng retrieval score như xác suất câu trả lời đúng hoặc như quyền truy cập. Tái dùng [pipeline dữ liệu RAG](/library/data-eng/rag-pipeline), không xây lại bài tổng quan data engineering.
