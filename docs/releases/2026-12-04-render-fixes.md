# Sửa hiển thị bài học đã kiểm chứng

Phát hành trên nền `b74da4cb221338fd830d86814359d547fdf8b556`, vốn đã chứa
hiệu năng app, tiếng Pháp, phần cốt lõi tiếng Anh và Data Engineering B1–B5.

Gói này chỉ gồm 15 file nguồn: một bài Databricks, bốn bài learn và hai bài
library DP-600, một bài Kafka và bảy bài System Design. Chuyển các nhãn sơ đồ
bị chồng vào ghi chú của bước tương ứng, dịch vị trí Consumer trong sơ đồ Kafka,
và ngắt đoạn mã/URI dài để đọc được trên mobile. Giữ các bước giảng, câu kiểm tra,
định danh và ý nghĩa của đoạn mã. Đây là nghiệm thu sửa hiển thị; các track này
vẫn còn công việc review kiến thức và kế hoạch học.

## Kiểm chứng

- Đối chiếu toàn bộ nguồn seed với bản nền bằng `node tests/render-release.mjs`:
  3.734 thẻ, 1.552 câu hỏi, 125 bài learn, 313 lesson path và 252 bài library;
  không thêm, mất hoặc đổi ID. Không thay nội dung thẻ/câu hỏi.
- Bằng chứng render trước phát hành khớp nguồn: 1.014 trạng thái sơ đồ
  desktop/mobile/dark, 45 kiểm motion và 108 lượt hiển thị library, không lỗi
  geometry hoặc JavaScript. API dùng fixture nguồn; không phải kiểm thực hành
  trên Databricks/Fabric/Kafka production.
- Chạy lại validate, content:check, typecheck, build và hai test retirement.
- Sao lưu D1 ngoài Git. Nạp backup vào SQLite riêng và chạy SQL seed thực:
  nội dung chỉ đổi 13 bài learn và hai bài library; thẻ, câu hỏi và các bảng
  lịch sử/tiến độ giữ nguyên, không lỗi khóa ngoại. Seed hiện hành cũng làm mới
  `concepts.created_at` và `articles.updated_at`; không tính các timestamp này
  là thay đổi nội dung.

Kết quả có máy đọc tại [render-fixes.json](2026-12-04-render-fixes.json).
Ảnh QA và dữ liệu backup riêng tư không thuộc commit.

Workflow `Check and deploy` chạy kiểm tra, migration, seed và deploy từ đúng commit.
Các sửa nội dung AI/Đức/Trung và quyết định chưa duyệt vẫn ở workspace review.
