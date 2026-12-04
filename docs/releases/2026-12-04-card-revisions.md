# Phát hành 50 bản sửa thẻ LLM/RAG hiện có

Trên nền `ba65249eb0d5abd80261272e9e0c61af520106ff`, sửa back/example của
50 thẻ trong `ai-llm-rag`: làm rõ token/context, sampling, embedding,
đánh giá truy hồi, chunking, quyền truy cập và giới hạn của vector search.
Không thêm thẻ, chuyển deck hoặc đổi front, ID, thứ tự, reading, tags.

Đây là một phần đã review của track AI, không phải nghiệm thu toàn track.
Giữ nguyên các mục liên quan 23 trường hợp migration cũ, hai đề xuất đổi front,
các cặp thẻ chờ quyết định trùng ý và những nội dung chưa review.
Không đưa curriculum AI mới, các batch Đức/Trung hay ảnh QA vào release.

## Kiểm chứng

- `node tests/card-release.mjs`: so sánh 706 file nội dung với commit nền;
  giữ ID của 3.734 thẻ, giữ nguyên toàn bộ 1.552 câu hỏi.
- 50 bản sửa khớp từng thẻ với nguồn đã review và 150 lượt render fixture
  desktop/mobile/dark trước đó. Hash biên nhận và ghi chú từng thẻ trong JSON bên cạnh.
  Đây không phải một lượt kiểm trình duyệt production mới. Kiểm text/overflow
  không chứng minh mọi vị trí cuộn đều tránh nút chat nổi; đề xuất UI còn riêng.
- Các ví dụ đã có kiểm tra số học, quyền và PostgreSQL 16.15/pgvector 0.6.0;
  không suy ra chất lượng embedding/model thật hoặc hiệu năng production.
- `npm run validate`, `npm run content:check`, `npm run typecheck`,
  `npm run build` và `python tests/question-retirement.py` đạt.
- Backup D1 mới được giữ riêng ngoài Git. SQL từ chính generator seed được thử
  trên bản sao trong bộ nhớ: chỉ 50 thẻ đổi back/example; không thêm/xóa ID,
  giữ nguyên các bảng lịch sử học và dữ liệu người dùng, không lỗi foreign key.
  Generator hiện hành cũng làm mới `articles.updated_at` và `concepts.created_at`;
  nội dung các bảng đó giữ nguyên. Không mô tả seed là hoàn toàn không đổi metadata.

## Phát hành

Push commit có giới hạn này lên main để workflow `Check and deploy` chạy checks,
migration hiện có, seed và deploy. Không thêm migration trong đợt này.
Sau khi CI xong, đối chiếu dữ liệu 50 thẻ trên D1 và kiểm root/health production.
Các file review còn dở trong workspace chính được giữ nguyên và không được stage.
