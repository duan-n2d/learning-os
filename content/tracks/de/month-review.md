# Tháng khởi động nền tảng: thay đổi và kiểm chứng

Lịch cũ yêu cầu 12 thẻ mới/ngày, 12 bài từng bước và dồn Perfekt/Präteritum/mệnh đề phụ/đuôi tính từ/viết A2 trong 30 phút/ngày. Phần đó vượt nền tảng mà người mới được học trước khi làm các nhiệm vụ. Đã sửa `month.yaml` thành tháng học bậc 1, tuần 4 chỉ mở đầu bậc 2 nếu đã qua mốc; không hứa đạt A2 sau 30 ngày.

| Phần | Lịch mới |
|---|---|
| Nhịp cơ sở | 24 buổi × 30 phút = 720 phút; 6 ngày nghỉ/bù trong 30 ngày |
| Học tập trung | 6 lesson path bậc 1 × 25 phút = 150 phút |
| Thực hành/ôn/sửa | 570 phút còn lại; không cộng lại 150 phút vào phần này |
| Bài từng bước bắt buộc | 4: phát âm, giống danh từ, sein/haben, khung câu |
| Số/giờ và checkpoint | Học qua path/tài liệu; không giả tạo thêm hai learn ID |
| Nhánh học tiếp | Chỉ nếu đã qua bậc 1: thêm 2 phiên cách/giới từ; tổng 200 phút học + 520 phút thực hành, vẫn 720 phút |
| Thẻ | Mục tiêu tiếp xúc 80 thẻ; pool ba deck hiện có 106 thẻ. Thẻ mới tối đa 4–5 khi còn sức, ưu tiên ôn đến hạn |
| Nghiệm thu nền tảng | sound-checkpoint 8/10 và mini-project 8/10; lưu sản phẩm và lỗi, không thay bằng điểm mock toàn kho |

`targets.words` đếm thẻ khác nhau đã được ôn, không phải số từ đơn đã dùng thành thạo. `mastered` là chỉ số lịch ôn của app; mã hiện đếm thẻ ở review state với FSRS stability ≥ 7 và đã ôn từ ngày bắt đầu. Mục tiêu 30 thẻ không thay đánh giá dùng ngôn ngữ. `targets.lessons=4` đếm learn hoàn thành, khác 6 lesson của path. Các mục tiêu quiz/mock vẫn cần số dương theo schema hiện tại; plan ghi rõ đây là tham khảo toàn kho, không phải điều kiện của tháng đầu.

## Bằng chứng và giới hạn

Đã render MonthScreen thực tế với YAML hiện tại bằng GET fixture ở hai trạng thái “chưa bắt đầu”/“đang học chậm” × desktop/mobile/dark = 6 lượt. Kiểm đủ bốn tuần, tám outcome, sáu chỉ số, các liên kết learn/deck và toàn bộ hướng dẫn; không tràn ngang hoặc lỗi JavaScript, không ghi database. Fixture không phải lịch sử học thật hoặc kiểm thử phép tổng hợp SQL của API.

Script đối chiếu nguồn trước/sau, schema, ID liên kết, số thẻ và phép tính 24×30 = 150+570 = 200+520. Bốn bài bắt buộc không chứa Perfekt/Nebensatz/viết A2; hai bài tuần 4 có điều kiện rõ. Evidence: [receipt](practice/runtime-evidence/month-review.json), [kiểm nguồn và ngân sách](practice/runtime-evidence/month-check.json), [render](practice/runtime-evidence/month-render-check.json), [npm](practice/runtime-evidence/month-bank-npm-checks.json).

UI chung vẫn khuyên làm thi thử ngay ngày 1 và dùng điểm tổng hợp để báo chậm/đạt. API lấy điểm mock cao nhất từ toàn lịch sử, còn bài ngắn là trung bình từ ngày bắt đầu và chưa lọc theo bậc. Vì thế không được kết luận đã sửa hoàn toàn trải nghiệm tháng cho người mới chỉ nhờ YAML và sáu lượt render xanh. Các giới hạn này cần sửa code theo phạm vi riêng, ghi trong [đề xuất code](code-review-proposals.md); lô này không sửa app.

Không đổi thẻ/câu hỏi hoặc ID; không seed/deploy. Lệnh `validate` và `content:check` được ghi trong receipt npm sau nguồn tháng cuối.
