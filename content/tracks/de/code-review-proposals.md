# Đề xuất code phục vụ mốc bậc và tháng nền tảng

Các mục dưới đây chưa triển khai. Phạm vi hiện tại chỉ sửa nội dung `content/tracks/de/`; không thêm field lạ vào YAML hoặc lặng lẽ coi metadata review là cấu hình seed.

## Phạm vi câu hỏi theo bậc

Hiện nút domain có thể lấy câu toàn domain; tên difficulty không tương đương bậc. Cần thiết kế phạm vi theo ID câu trong ánh xạ đã review, điều kiện học trước và trạng thái chờ duyệt. Khi không đủ số câu, báo thiếu thay vì bù bằng câu chưa học. Khi tạo đề, lưu danh sách ID/phạm vi thực tế để kết quả kiểm chứng được. Xem `practice/runtime-evidence/bank-stage-map.json`; chưa có code đọc file review này.

Tiêu chí kiểm: đề nền không có câu Perfekt hoặc mệnh đề phụ; câu chờ quyết định không được dùng qua mốc mới; đề thiếu không âm thầm đổi domain/bậc; seed lại không làm mất ID đã duyệt. Tỷ lệ difficulty phải tính trên bộ thực sự được chọn, không suy từ toàn ngân hàng.

## Chỉ số và lời nhắc tháng

`src/screens/Month.tsx` vẫn có lời nhắc “Làm một bài thi thử ngay ngày 1” khi chưa có mock; verdict chung còn gợi ý tăng thẻ mới hoặc bài học khi chậm. Điều đó có thể đẩy người mới sang nội dung chưa học hoặc quá tải, dù tháng mới đã giới hạn 30 phút.

`worker/month.ts` hiện:

- Tính `quiz_pct` bằng trung bình bài ngắn toàn track từ ngày bắt đầu, chưa có phạm vi bậc.
- Tính `mock_pct` bằng điểm cao nhất của bài dài toàn lịch sử; đặt lại ngày 1 không xóa hoặc giới hạn danh sách này về tháng mới.
- Tính `overall` bằng trung bình sáu chỉ số và dùng nó để báo đạt/chậm. Đây chưa phải kiểm năng lực trong outcome hay điều kiện qua mốc.

`scripts/seed.mjs` yêu cầu cả sáu target là số dương. Vì vậy YAML chưa thể đánh dấu mock “chưa áp dụng” mà không đổi schema/code. Không đặt một con số giả như 1% chỉ để né validation.

Đề xuất: cho phép chỉ số không áp dụng theo giai đoạn bằng một thiết kế schema được duyệt riêng; loại chỉ số đó khỏi mẫu số overall; đưa mốc nền vào lời nhắc của người mới; ghi rõ cửa sổ thời gian và phạm vi của điểm. Mỗi metric cần nhãn trung thực như “cao nhất toàn lịch sử” nếu vẫn dùng quy tắc đó. Nhánh người đã có nền có thể làm mock chẩn đoán, nhưng điểm cao không tự chấm phát âm/nói hoặc bài viết chưa được đánh giá.

Tiêu chí kiểm: người mới chưa học quá khứ không bị buộc làm đề A2 để thấy tiến độ hợp lý; mock cũ không giả thành cải thiện tháng mới; đặt lại ngày 1 có semantics rõ; trường hợp không có dữ liệu hiển thị “chưa đo” thay cho điểm năng lực bằng 0; hành vi legacy được kiểm khi đổi schema. Không triển khai code này trong lô review nội dung hiện tại.

## Viết và đánh giá độc lập

Rubric trong guide là tự chấm. Render thành công, stub essay grader hoặc một điểm quiz chữ không chứng minh chấm đúng văn bản/nghe/nói. Nếu triển khai đánh giá tự động, cần lưu bài nộp, phiên bản rubric và phản hồi có căn cứ; công bố phần chưa đo. Không biến completion của UI thành chứng nhận CEFR/Goethe.
