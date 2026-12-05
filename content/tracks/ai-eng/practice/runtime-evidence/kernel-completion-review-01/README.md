# Bằng chứng bổ sung 24 target kernel

- `native.json`: thực thi đúng tám block Python đang hiển thị trong bài; 24 target, 48 assertion. Neo4j chạy riêng ở loopback 17688, có query/transaction/constraint thật; phần còn lại gồm SQLite/process/thread hoặc oracle tính toán trên dữ liệu giả. Không có lời gọi LLM hoặc ghi production.
- `render.json`: 32 presentation bài library và 32 Focus guide ở mobile/desktop, sáng/tối; kiểm heading, link bài, guide, code block, overflow và page error. Dùng API fixture. Ảnh giữ ở thư mục tạm trên máy, không coi là kiểm D1 hoặc mọi dòng/hit target/accessibility.
- `projected-checks.json`: mô phỏng 109 thay thế trên 350 câu, kiểm ID, stem trùng chính xác, prerequisite và 1.096 probe hàm chấm. Không tự chấm sự độc lập về ý nghĩa bằng điểm tương đồng từ vựng.
- `path-transition.json`: đối chiếu 82 object lesson trước đó giữ nguyên, thêm đúng tám lesson; path chưa phát hành.

Xem `../../../kernel-completion-semantic-review-01.md` để đọc phân biệt từng target và hai sửa nháp O13/O17. Không thay source câu hỏi, không seed/deploy giáo trình trong lần kiểm này. Không dùng số lượng target đã có nháp để kết luận toàn track hoàn tất.
