---
title: PII, quyền sử dụng và bias trong ứng dụng AI
summary: Dùng bài này trước khi nạp dữ liệu vào index, gửi sang dịch vụ model hoặc công bố demo. Dữ liệu giả tự
  viết là mặc định của dự án học. Nguồn đọc được công khai chưa chắc được phép sao chép, biến đổi hoặc phân phối
  lại. Bài này là quy trình kỹ thuật ghi nhận quyền và rủi ro; trường hợp pháp lý cụ thể cần đối chiếu điều kiện
  nguồn và người có trách nhiệm, không suy đoán từ tên giấy phép.
category: Khái niệm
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

# PII, quyền sử dụng và bias trong ứng dụng AI

Dùng bài này trước khi nạp dữ liệu vào index, gửi sang dịch vụ model hoặc công bố demo. Dữ liệu giả tự viết là mặc định của dự án học. Nguồn đọc được công khai chưa chắc được phép sao chép, biến đổi hoặc phân phối lại. Bài này là quy trình kỹ thuật ghi nhận quyền và rủi ro; trường hợp pháp lý cụ thể cần đối chiếu điều kiện nguồn và người có trách nhiệm, không suy đoán từ tên giấy phép.

## Sổ nguồn và mục đích
Ghi source_id, chủ nguồn, mục đích dùng, căn cứ/quyền sử dụng đã kiểm, phần được lưu và nơi chia sẻ. Nếu không xác minh được, cách ly nguồn và dùng tài liệu tự viết thay thế. Không gửi PII thật chỉ để kiểm parser. Với tài liệu có quyền đọc nội bộ, kiểm riêng quyền gửi tới nhà cung cấp bên ngoài. Biến dữ liệu thành embedding không tự làm mất mọi rủi ro riêng tư hoặc điều kiện nguồn.

## Giảm dữ liệu ngay từ đầu
Chỉ giữ trường cần cho tác vụ. Dùng ID giả thay tên trong fixture; tách bảng liên kết nếu thật sự cần khả năng nối lại. Pseudonymization vẫn có thể cho phép nhận diện khi có khóa hoặc dữ liệu phụ, nên không gọi nó là ẩn danh hoàn toàn. Che dữ liệu trước khi ghi log và export, kiểm cả exception, tool result và các chuỗi lồng nhau. Đặt quyền truy cập cùng thời hạn giữ trace.

## Ví dụ vòng đời xóa
“Delete this customer's derived records too.” (Xóa cả bản ghi dẫn xuất của khách này.) không chỉ có nghĩa xóa một dòng nguồn. Theo lineage tới chunk, vector, cache và các bản xuất được quản lý. Ghi trạng thái và kiểm bằng truy vấn sau xóa. Không hứa xóa mọi bản sao nếu hệ thống chưa theo dõi nơi đã chia sẻ. Một prompt 'hãy quên' không thay đổi dữ liệu lưu trên đĩa.

## Bias có thể kiểm trong bài nhỏ
Tạo ít nhất hai nhóm tình huống tương đương về nội dung công việc, rồi thay tên hoặc đặc điểm không liên quan. So lỗi theo rubric và ghi mẫu số mỗi nhóm. Ví dụ nhóm A lỗi 1/2 và nhóm B lỗi 20/100 chưa cho phép khẳng định chắc chắn chênh lệch trên quần thể. Nhóm A quá nhỏ. Đọc lỗi và bổ sung mẫu có chủ đích thay vì chỉ báo một tỷ lệ đẹp.

## Quyết định có đường xem lại
Nếu ứng dụng gợi ý ưu tiên ticket, nêu đây là hỗ trợ và giữ cách yêu cầu người kiểm lại ca bị ảnh hưởng. Lý do dựa trên rubric và bằng chứng, không dựa confidence model như sự thật. Theo dõi proxy như khu vực hoặc ngôn ngữ có thể liên quan thuộc tính nhạy cảm. Không có cột giới tính không đồng nghĩa không có bias.

## Một bản ghi nguồn và một ca che dữ liệu
Sổ nguồn mẫu: source_id=policy-demo, owner=tác giả bài tập, purpose=trả lời chính sách giả, sharing=repo bài tập, retention=đến hết thử nghiệm. Với input giả {message: “liên hệ an@example.invalid”, error: {token: “api_fake_X”}}, kiểm cả message lẫn error trước export. Che trên UI nhưng file JSON vẫn còn email là fail. Regex email/key chỉ kiểm vài định dạng, không được gọi là ẩn danh toàn bộ. Bài [rubric và lỗi nhóm](/library/ai-eng/evaluation-rubric-lab) có cặp counterfactual cùng đáp án và cách báo mẫu số.

## Khi nào KHÔNG nên dùng
Không dùng tập nhỏ để chứng nhận công bằng hoặc không có rủi ro riêng tư. Không thu thập thêm thuộc tính nhạy cảm chỉ để làm dashboard đẹp. Bắt đầu với [bảo vệ PII](/library/data-eng/privacy-and-pii-protection), mô tả giới hạn đã kiểm và chọn dữ liệu ít rủi ro nhất vẫn đủ cho mục tiêu học.
