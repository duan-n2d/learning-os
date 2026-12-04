# Sửa 34 câu LLM và RAG đã review

Phát hành trên nền `da24ea80a694813cee2141407930e19e361901d9`.
Chỉ cập nhật lựa chọn, đáp án tương ứng và lời giải của 34 câu hiện có trong hai bank LLM/RAG.
Giải thích rõ state của API, giới hạn sampling, embedding và đánh giá RAG;
bổ sung điều kiện về quyền truy cập, cache, citation và phiên bản dữ liệu.
Rubric tự luận yêu cầu đo lỗi trước khi kết luận nguyên nhân.

Giữ stem, loại câu, difficulty, thứ tự và ID của toàn bộ câu hiện có.
Không nhập các câu mới hoặc blueprint AI chưa phát hành. Câu LLM Q8 còn lỗi trong stem
được giữ nguyên để chờ duyệt. Các nhóm trùng ý còn chờ quyết định riêng;
đây là nghiệm thu các bản sửa cụ thể, chưa phải nghiệm thu toàn track.
Các thay đổi thẻ AI, Đức, Trung và các track chuyên môn đang review không thuộc commit này.

## Kiểm chứng

- `npm run validate`, `npm run content:check`, `npm run typecheck`, `npm run build` và hai test retirement đạt.
- `node --experimental-strip-types tests/question-release.mjs`: đối chiếu 595 nguồn seed,
  giữ nguyên 3.734 thẻ, 1.552 câu hỏi, 125 bài learn, 313 lesson path và 252 bài library;
  không đổi ID. Kiểm 265 ca bằng thân hàm chấm thực của worker; phần judge tự luận dùng stub,
  không phải đánh giá chất lượng AI thật.
- 34 bản ghi khớp chính xác nguồn đã qua 102 lượt hiển thị desktop/mobile/dark ở đợt review trước;
  không lỗi tràn trang. Bằng chứng được chọn theo ID, không tính các câu ngoài bản phát hành.
- Sao lưu D1 ngoài Git. Thực thi SQL seed thật trên bản sao SQLite riêng: chỉ 34 câu đổi,
  không thêm/xóa ID, thẻ/deck/lesson và các bảng lịch sử/tiến độ giữ nguyên, không lỗi khóa ngoại.
  Không đưa backup hoặc ảnh QA vào commit.

Chi tiết từng câu, hash nguồn, kết quả ID và phạm vi kiểm tại
[question-revisions.json](2026-12-04-question-revisions.json).
Workflow triển khai chạy migration/seed/deploy từ đúng commit đã push.
