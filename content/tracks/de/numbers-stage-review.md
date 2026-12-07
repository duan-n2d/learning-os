# Bổ sung nền tảng số–giờ và ánh xạ bậc

Đã viết [Số, giờ và đọc lịch hẹn từ dữ kiện](library/numbers-time-and-schedules.md), bù khoảng trống của lesson numbers-time đang chỉ dẫn ôn thẻ. Bài có bảng số0–13, cách ghép đến100, các dạng16/17/30/60/70, giá tiền, mã số giả, giờ24giờ/giờ thân mật, mốc/thời lượng, tình huống giữ dữ kiện và bài đổi lịch có lời giải. Phần đặt câu yêu cầu học Präsens/V2 trước; không yêu cầu Perfekt hay mệnh đề phụ.

Đã tạo [bảng sáu bậc](stage-blueprint.md) và stage-coverage-map.json, ánh xạ đủ29lesson path,14learn,32library và20deck hiện có. Bảng tách giờ học tập trung và thực hành, nêu năng lực đo được, điều kiện vào, nơi thiếu bài và nguy cơ dùng cả deck có kiến thức chưa dạy. Đích dự kiến37lesson gồm29ID cũ,7checkpoint và một bài sở thích; **chưa áp dụng các thay đổi path/month đó**.

Kiểm chứng:

- Bài mới render bằng React/Markdown/CSS thật ở desktop/mobile/dark:3trạng thái, không tràn ngang hoặc lỗiJavaScript. API nội dung dùng fixture, không ghiD1.
- Tám phép kiểm tham chiếu xác nhận các mốc giờ/thời lượng/đến sớm bằng datetime, gồm hai tình huống09:15–10:45 và14:30–15:15. Không coi đó là chấm phát âm hoặc đánh giá năng lực người học.
- Hai mục từ Duden sechzehn/siebzehn trả200; hash/IPA ở numbers-stage-check.json. Các dạng còn lại và câu mẫu được review bằng ngôn ngữ, không giả nhận đã kiểm âm học toàn bộ.
- Bằng chứng render liên kết hiện hành:14learn/234trạng thái sơ đồ và32library/96trạng thái, mọi SHA khớp nguồn. Giữ đủ15slug library gốc.
- `npm run validate` và `npm run content:check` đều exit0. So ID: giữ681thẻ và29lesson path; không đổi thêm câu hỏi. Không seed/deploy.

Chưa hoàn tất: gắn bài số–giờ vào path và triển khai checkpointB1; ánh xạ125dòng ngân hàng theo bậc; xử lý phạm vi lấy câu kiểm; sửa month đang nhồi mục tiêuA2 vào tháng đầu; kiểm trùng ý giữa các mục đích sử dụng. Grad và10stem vẫn chưa áp dụng. Không coi một bài mới hoặc bản ánh xạ là hoàn thành toàn track.

Bằng chứng máy đọc: [numbers-stage-check.json](practice/runtime-evidence/numbers-stage-check.json), [stage-coverage-map.json](practice/runtime-evidence/stage-coverage-map.json), [current-render-check.json](practice/runtime-evidence/current-render-check.json).
