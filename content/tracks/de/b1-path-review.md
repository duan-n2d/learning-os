# Bậc 1: tích hợp bài học và mốc tự kiểm

Đã gắn bài số–giờ vào lesson `numbers-time`, đặt lesson này sau Präsens và vị trí động từ khi cần tự đặt câu. Chương nền tảng hiện đi theo thứ tự: phát âm → giống/số nhiều → Präsens → vị trí động từ → số/giờ → mốc. Chuyển chương luyện thi về cuối để bài đọc A2 không xuất hiện trước phần học nền tảng; giữ nguyên nội dung của các lesson thuộc chương đó.

Thêm `sound-checkpoint`, tên hiển thị **Mốc: Bậc 1 — Câu cơ bản và lịch cá nhân**. “Bậc 1” là chặng nội bộ, không phải CEFR B1. Mốc có:

- Bảy dòng “Tôi làm được…”, ôn bằng deck số–giờ và các bài nguồn liên quan.
- Bài tự kiểm cố định 10 câu/12 phút; mỗi câu 1 điểm, đạt từ 8/10. Không thay bằng bài ngẫu nhiên toàn phần từ vựng chưa lọc theo bậc.
- Mini-project hồ sơ và lịch học của Lan: dữ kiện giả, sáu câu giới thiệu, dòng lịch và hai câu hỏi. Có mẫu dịch Việt, thang 10 điểm, ngưỡng 8/10 và điều kiện bắt buộc giữ đúng lịch.
- Hướng dẫn ôn theo nhóm câu sai và gợi ý nếu kẹt. Lưu sản phẩm để bậc sau bổ sung nhu cầu/lịch hẹn.

25 phút của mốc tách thành 12 phút kiểm, 5 phút đối chiếu và 8 phút ghi lỗi. Mini-project khoảng 45 phút nằm trong giờ thực hành riêng; bài số–giờ cũng nêu phiên đổi dữ kiện riêng. Không coi tổng phút path là tổng thời gian luyện tập hoặc bằng chứng đạt trình độ ngôn ngữ.

Hiện có **30 lesson/750 phút**, giữ đủ 29 ID cũ và thêm một ID. Bậc đầu có sáu lesson/150 phút học tập trung; ngân sách thực hành trong blueprint vẫn là dự kiến 5 giờ. Ngoài lesson số–giờ, nội dung 28 lesson cũ khác giữ nguyên. Không sửa thẻ hoặc ngân hàng câu hỏi trong lô này.

Kiểm giao diện thật trên desktop/mobile/dark đủ sáu lesson nền tảng: 18 lượt. Kiểm thấy dòng đáp án viết liền gây tràn trên mobile; đã thêm khoảng trắng, chạy lại và xác nhận không tràn ngang/lỗi JavaScript. Đã xem trực tiếp ảnh checkpoint mobile. Giao diện, dữ liệu YAML và SHA bằng chứng khớp nhau; các API trong lần kiểm dùng fixture GET, không ghi D1.

Kiểm lịch sử path dựng lại trạng thái trước lô này, rồi kiểm chính xác mọi thay đổi được phép: thứ tự chapter/lesson, guide/resource của numbers-time và một checkpoint. Các bộ kiểm lô trước vẫn kiểm nguyên trạng thái lịch sử 29 lesson; bộ kiểm mới xác nhận 30 lesson hiện tại. Không bỏ qua khác biệt mới để làm các kiểm cũ xanh.

`npm run validate` và `npm run content:check` đều đạt trên bản cuối. Bằng chứng: [b1-path-check.json](practice/runtime-evidence/b1-path-check.json), [b1-path-review.json](practice/runtime-evidence/b1-path-review.json), [b1-path-render-check.json](practice/runtime-evidence/b1-path-render-check.json).

Đây là mốc tự chấm trong guide; chưa có chấm tự động, chọn câu theo bậc hoặc chặn thao tác “Đánh dấu đã nắm”. Còn sáu checkpoint chapter, các mốc bậc sau, ánh xạ ngân hàng và month cần triển khai. Grad và 10 stem chờ duyệt chưa áp dụng. Không seed/deploy; chưa nghiệm thu toàn track.
