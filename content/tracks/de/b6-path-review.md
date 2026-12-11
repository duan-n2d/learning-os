# Bậc 6 — Tự kiểm tích hợp và sửa hồ sơ

Đã sửa hai guide chương Goethe và thêm `goethe-checkpoint`. Cả bảy chapter hiện kết thúc bằng lesson `<chapter>-checkpoint`; path có 37 lesson/925 phút học. Giữ toàn bộ 29 ID lesson ban đầu. Bậc 6 gồm ba lesson/75 phút học, ngân sách thực hành dự kiến 6 giờ riêng trong blueprint. Chưa nghiệm thu toàn track vì còn ngân hàng/difficulty/month và trùng ý.

Bài [Phiếu tự kiểm tích hợp](library/integrated-self-check.md) bổ sung 30 câu tự biên soạn, gồm 10 ngữ pháp, 10 từ trong tình huống và 10 đọc từ cùng một thông báo mới. Mỗi câu có đáp án và căn cứ; không chép đề thi chính thức. Phiếu làm trong 45 phút ở phiên thực hành riêng, đạt từ 21/30 (70%). Không đổi cấu hình hoặc câu hỏi ngân hàng để tạo phiếu này.

Checkpoint có bảy dòng “Tôi làm được” và bài chapter 10 câu/12 phút về cách tự kiểm, đạt ít nhất 8/10. Bài chapter không thay bài ngôn ngữ 30 câu. Dự án dùng hai văn bản bậc 5 và phản hồi mới: Mai đồng ý lịch gặp; văn phòng đổi giờ đề nghị từ 10 sang 11, Lan rảnh giờ đó. Người học cập nhật hai văn bản và giải thích ba thay đổi về giờ, hành động email, trạng thái tin nhắn. Rubric 20 điểm, đạt ít nhất 16 và bắt buộc đúng lịch/người nhận/hành động xác nhận. Ba kết quả được giữ riêng, không cộng để gọi thành điểm Goethe.

Kiểm chứng:

- Toàn bộ 37 guide × desktop/mobile/dark: 111 lượt hiển thị React/Markdown thực tế, không tràn ngang hoặc lỗi JavaScript. Đã xem ảnh mobile mốc cuối. GET fixture không ghi database, không kiểm backend persistence hoặc inline learn preview.
- Bài mới: 3 lượt hiển thị. Sau khi review câu đọc cuối, đã ghi rõ giờ văn phòng thuộc thứ Ba để câu hỏi thứ Tư không bị hiểu như một lịch chung; render lại khớp nguồn cuối.
- Bằng chứng toàn library hiện là 40 bài/120 trạng thái, toàn learn là 14 bài/234 trạng thái sơ đồ; nguồn cũ không đổi được đối chiếu hash với lần render trước. Không báo đã chạy lại toàn bộ sơ đồ trong lô này.
- Script đối chiếu receipt, phạm vi sửa và ID; tính 17:15–18:45 = 90 phút, 21/30 = 70%, rubric 8+4+4+4 = 20. Đây là phép kiểm tham chiếu, không phải máy chấm bài viết hoặc phát âm.
- Kiểm trùng đoạn dài library/learn: 519 đơn vị, không trùng nguyên văn sau chuẩn hóa. Chưa kết luận không trùng ý toàn track.
- 681 ID thẻ còn đủ; 123 ID câu hỏi gốc còn đủ và chỉ có hai ID mới Q9/Q10 đã duyệt từ trước. Lô bậc 5–6 không đổi thêm ID thẻ/câu hỏi. Không seed/deploy.

Bằng chứng: [kiểm bậc 6](practice/runtime-evidence/b6-path-check.json), [receipt nguồn](practice/runtime-evidence/b6-path-review.json), [render toàn path](practice/runtime-evidence/b6-path-render-check.json), [kiểm npm](practice/runtime-evidence/b6-npm-checks.json).

Còn phải ánh xạ 125 câu theo bậc, tính mục tiêu difficulty theo domain, sửa lịch month và kiểm trùng ý liên mục. `Grad` và 10 stem vẫn là đề xuất chưa được áp dụng. Hai trang tài liệu luyện chính thức từng trả 403 vẫn cần kiểm độc lập; không dùng kết quả phiếu nội bộ để tuyên bố đã kiểm đủ bốn kỹ năng hoặc đủ điều kiện dự thi.

Kiểm cuối sau chỉnh thông báo thứ Ba: `npm run validate` và `npm run content:check` đều exit 0. Receipt npm và báo cáo tổng đã cập nhật nguồn cuối; không seed/deploy.
