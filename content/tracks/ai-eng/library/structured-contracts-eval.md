---
title: Hợp đồng đầu ra, validation và eval LLM
summary: Dùng đầu ra có cấu trúc khi phần mềm cần đọc kết quả model để thực hiện bước tiếp theo. Ví dụ yêu cầu hỗ
  trợ được trích thành ticket_id, category, priority và due_date. Một chuỗi nghe hợp lý chưa phải dữ liệu hợp lệ.
  Hợp đồng phải nói trường nào bắt buộc, giá trị nào được phép và cách biểu diễn thiếu bằng chứng, rồi được kiểm
  ở backend trước khi chuyển downstream.
category: Chiến lược
level: beginner
minutes: 10
order: 20
concepts:
- ai/structured-output
- ai/embeddings
- ai/evaluation
tags:
- b2
---

# Hợp đồng đầu ra, validation và eval LLM

Dùng đầu ra có cấu trúc khi phần mềm cần đọc kết quả model để thực hiện bước tiếp theo. Ví dụ yêu cầu hỗ trợ được trích thành ticket_id, category, priority và due_date. Một chuỗi nghe hợp lý chưa phải dữ liệu hợp lệ. Hợp đồng phải nói trường nào bắt buộc, giá trị nào được phép và cách biểu diễn thiếu bằng chứng, rồi được kiểm ở backend trước khi chuyển downstream.

## Chuẩn bị trước SDK
Viết schema Pydantic và kiểm dữ liệu viết tay trước. Chọn enum cho category và priority; ticket_id là chuỗi để không mất số không đầu. due_date có thể nullable khi nguồn không nói ngày. Quy định trường thừa bị từ chối trong bài này. Phân biệt required với nullable: một trường bắt buộc có thể nhận null nếu kiểu cho phép. Kiểm thêm quan hệ nghiệp vụ mà kiểu dữ liệu không tự biểu diễn.

## Adapter mỏng
Đặt một hàm quanh SDK để ứng dụng nhận kết quả success, refusal hoặc error có cấu trúc. Không rải tên SDK khắp parser, evaluator và UI. Mock lần lượt cho thành công, từ chối, timeout, JSON bị cắt và trường sai. Các nhánh này là kiểm kỹ thuật offline; chúng không cho phép khẳng định model thật đạt độ đúng nào. Khi đổi nhà cung cấp, kiểm hợp đồng dịch vụ và chạy lại eval hành vi.

## Ví dụ và oracle
Nguồn nói “Please review ticket 0012; no deadline is set.” (Hãy xem ticket 0012; chưa đặt hạn.) Kết quả cần giữ ticket_id là 0012 và ngày là null. Chuỗi 12 hợp kiểu số nhưng sai ID; ngày tự bịa đúng định dạng vẫn sai nội dung. Ghi oracle cho từng trường và phép chuẩn hóa cho phép. Một ca chỉ đạt khi các trường yêu cầu đúng theo rubric, không chỉ parse thành công.

## Sửa lỗi có giới hạn
Lỗi mạng tạm thời và lỗi schema có thể có chính sách thử lại khác nhau. Bài này cho tối đa hai retry; mọi call lỗi vẫn tính usage và deadline. Với dữ kiện thiếu, không gọi lại vô hạn để ép model tạo một giá trị. Trả trạng thái cần người kiểm hoặc null theo hợp đồng. Log mã lỗi đã che dữ liệu, số lần thử và phiên bản prompt để truy nguyên thất bại.

## So prompt sớm
So hai prompt trên cùng validation; báo exact-match toàn ca, độ đúng từng trường, tỷ lệ schema lỗi, refusal, latency và usage. Khóa cấu hình trước 20 ca test giữ riêng; mục tiêu dự án là ít nhất 16 ca đạt. So cả baseline từ B1 để biết model thêm giá trị ở nhóm nào. Nếu chưa gọi model thật, báo cổng chất lượng model chưa đo. Tuyến kỹ thuật offline vẫn có thể đạt bằng kiểm thử riêng; xem [Hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates). Không thay kết quả model bằng oracle.

## Bài làm có dữ liệu và kết quả mẫu
Đọc [schema ticket và hai prompt](/library/ai-eng/ticket-schema-worked-example) để chạy hợp đồng bốn trường. Bảng sáu response tách rõ schema pass nhưng nhãn sai, missing, null, extra và ngày không tồn tại. Với email “T001 bị tính phí hai lần, cần xử lý khẩn, chưa có hạn”, oracle là billing/high/null. Chỉ thay priority thành normal phải làm correctness fail dù parser vẫn pass. Lưu response gốc ở dữ liệu giả, mã lỗi an toàn ở report; không in toàn ValidationError có thể chứa input.

## Khi nào KHÔNG nên dùng
Không dùng schema để thay phân quyền hoặc xác minh sự thật. Một output hợp enum vẫn có thể chọn sai nhãn. Không tạo adapter quá tổng quát che mọi lỗi nhà cung cấp; chỉ giữ hợp đồng cần cho bài. Đầu ra của model là dữ liệu đề xuất, không có quyền tự cấp phép hành động cho backend.
