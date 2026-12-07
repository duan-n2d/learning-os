# Bậc 5 — Đọc và viết theo người nhận

Đã sửa ba guide kỹ năng và thêm `skills-checkpoint`. Path hiện có 36 lesson, 900 phút học; bậc 5 gồm bốn lesson, 100 phút học, thực hành dự kiến 8 giờ riêng theo blueprint. Giữ toàn bộ 29 ID lesson gốc; không sửa thẻ hoặc ngân hàng câu hỏi trong lô này.

Bài library mới [Đọc bằng bằng chứng](library/reading-evidence-and-short-texts.md) có ba văn bản tự biên soạn, bản dịch, mười nhận định cùng lời giải dẫn căn cứ, và biến thể đổi dữ kiện. Bài phân biệt sai với chưa nêu, thời gian của các chủ thể khác nhau, lời đề nghị với xác nhận. Ba nhãn tự luyện không được mô tả là cấu trúc bắt buộc của đề Goethe. Phần viết tái dùng bài library và learn đã có, không tạo một bản bài giảng viết thứ hai.

Mốc gồm bảy dòng “Tôi làm được”, 10 câu cố định/15 phút, đạt ít nhất 8/10 và hướng dẫn quay lại bài cụ thể. Dự án nối tiếp `ho-so-lan-b4`: chuyển chuyện lỡ tàu thành tin nhắn cho Mai và email cho bà Becker; giữ riêng sự cố quá khứ, lý do bận lịch mới và điều chưa được xác nhận. Hai mẫu có 30/49 từ theo cách đếm đã nêu. Khoảng 25–35/45–60 từ là yêu cầu luyện nội bộ, không gán cho mọi bài thi. Sản phẩm đạt ít nhất 16/20 theo rubric, đồng thời giữ đúng người nhận/ngày giờ/trạng thái. Người học tự chấm; chưa có bằng chứng giáo viên hoặc bộ chấm tự động đánh giá bài viết tự do.

Kiểm chứng:

- React/Markdown thực tế: 34 guide thuộc sáu chapter đầu × desktop/mobile/dark = 102 lượt hiển thị; bài library mới 3 lượt. Không tràn ngang hoặc lỗi JavaScript. Đã xem ảnh mobile của checkpoint. Dữ liệu phục vụ bằng GET fixture; không ghi database. Phần learn được kiểm bằng bằng chứng riêng, adapter path không kiểm inline preview.
- Lần render đầu phát hiện thiếu khoảng trắng sau số thứ tự đáp án 2. Đã sửa, ghi trong receipt và chạy lại toàn bộ 102 lượt; kết quả cuối khớp SHA nguồn hiện tại.
- Tổng bằng chứng render hiện phủ 39 library/117 trạng thái và toàn bộ 14 learn/234 trạng thái sơ đồ; các nguồn không đổi được đối chiếu hash, không giả báo đã chạy browser lại cho mọi bài.
- Kiểm ID: 681/681 ID thẻ giữ nguyên; 123/123 ID câu hỏi gốc còn đủ, chỉ hai ID mới từ Q9/Q10 đã duyệt trước; không phát sinh đổi ID ở lô bậc 5. Kiểm trùng đoạn dài library/learn: 497 đơn vị, không trùng nguyên văn sau chuẩn hóa. Đây chưa phải kết luận không trùng ý toàn track.
- `npm run validate` và `npm run content:check`: cùng exit 0 sau bản sửa Markdown cuối. Không seed/deploy.

Bằng chứng: [b5-path-check.json](practice/runtime-evidence/b5-path-check.json), [receipt nguồn](practice/runtime-evidence/b5-path-review.json), [render path](practice/runtime-evidence/b5-path-render-check.json), [kiểm npm](practice/runtime-evidence/b5-npm-checks.json).

Chưa nghiệm thu toàn track. Còn chapter/mốc cuối, ánh xạ 125 câu theo bậc và mục tiêu difficulty, điều chỉnh month, kiểm trùng ý và các đề xuất `Grad`/10 stem đang chờ duyệt.
