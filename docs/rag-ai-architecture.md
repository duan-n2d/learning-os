# Kiến trúc AI và RAG của Learning OS

## Trạng thái triển khai

Learning OS đã có RAG. Chat và Second Brain tìm nguồn trong dữ liệu học, chọn trích đoạn rồi đưa vào ngữ cảnh trước khi gọi model. Bản phát hành 05/12/2026 ghi nhận semantic search đã được triển khai với công tắc mặc định tắt. Workflow trên `main` ngày 24/12/2026 xác nhận bước deploy Worker và migration D1 thành công. Trạng thái consent, độ phủ chỉ mục và khả năng gọi model của workspace production hiện tại cần kiểm tra trong phiên đã xác thực. [Bản phát hành semantic search](releases/2026-12-05-semantic.md), [workflow deploy](https://github.com/duan-n2d/learning-os/actions/runs/51570903844).

| Thành phần | Đang có trong mã nguồn | Giới hạn liên quan đến bài giảng mới |
| --- | --- | --- |
| Nội dung khóa học | YAML bài giảng và Markdown thư viện được seed vào D1. Goethe A1/A2, IELTS, DELF và HSK có chỉ mục FTS5 theo bước. `searchLearning` vẫn dùng từ khóa, alias và liên kết concept đã duyệt cho các ngữ cảnh tìm kiếm chung. | Chỉ mục theo bước dùng các bài luyện thi đã seed. [Migration FTS5](../migrations/0028_lesson_step_courses.sql), [truy xuất khóa học](../worker/learning.ts) |
| Kho cá nhân | D1 lưu phiên bản và đoạn văn. FTS5/BM25 tìm từ khóa. Khi có consent, Workers AI tạo embedding BGE-M3 và Vectorize trả ứng viên để hợp nhất thứ hạng với FTS. Worker đọc lại D1 để xác thực phiên bản, track và điều kiện kiểm duyệt. | Vectorize hiện phục vụ kho cá nhân. Chế độ local của Second Brain dùng từ khóa và concept, với endpoint model do người vận hành cấu hình. [Kho cá nhân](../worker/knowledge.ts), [semantic search](../worker/semantic.ts), [Second Brain](../worker/brain.ts) |
| Chat và dẫn chứng | Chat trong bước học ưu tiên bước đang mở và tìm thêm trong đúng kỳ thi và cấp độ của bài. Worker tạo liên kết từ mã nguồn hợp lệ. Chat chung vẫn tìm kho cá nhân và tài liệu học. Second Brain lưu mã nguồn và đoạn trích trong lượt chạy. | Mã nguồn hợp lệ chứng minh đoạn đã được cung cấp cho model. Đánh giá độ đúng của lập luận vẫn cần đối chiếu với nội dung đoạn. [Chat Worker](../worker/chat.ts), [giao diện Chat](../src/components/ChatBubble.tsx) |
| Provider và vận hành | `ai.ts` điều phối Gemini, Groq, OpenRouter và Workers AI theo cấu hình với retry và fallback. D1 lưu metadata lượt trả lời. Queue và cron khôi phục các job lập chỉ mục kho cá nhân. | Dữ liệu đánh giá retrieval hiện có quy mô nhỏ. Cần đo riêng khả năng tìm đúng nguồn và chất lượng câu trả lời trước khi chọn model hoặc mở rộng Vectorize. [AI adapter](../worker/ai.ts), [cấu hình Wrangler](../wrangler.jsonc), [đánh giá Chat](chat-quality-evaluation.md) |

## Luồng đề xuất

```mermaid
flowchart TD
  YAML["YAML bài giảng và Markdown thư viện"] --> Seed["Seed theo bài, bước và phiên bản"]
  Seed --> D1["D1 nội dung gốc"]
  Seed --> FTS["D1 chỉ mục từ khóa khóa học"]
  Personal["Kho cá nhân đã duyệt"] --> D1
  Personal --> SearchPersonal["FTS5 và Vectorize khi có consent"]
  Request["Chat trong bài học hoặc Second Brain"] --> Context["Xác thực track, bài, bước và ngữ cảnh hội thoại"]
  Context --> FTS
  Context --> SearchPersonal
  Context --> Rank["Lọc, xếp hạng và chọn bằng chứng"]
  FTS --> Rank
  SearchPersonal --> Rank
  D1 --> Rank
  Rank --> Provider["AI adapter hiện có"]
  Provider --> Reply["Kiểm mã nguồn, lưu metadata và trả liên kết"]
```

### 1. Gắn ngữ cảnh bài đang học và dẫn nguồn vào Chat

Nút **Hỏi AI về bước này** có ở các bài luyện thi được nhận diện theo ID bài. Request gửi `lesson_context: { lesson_id, step_index }` với chỉ số bắt đầu từ 0. Worker kiểm tra phạm vi và đọc bước từ D1. Nội dung quiz không được đưa vào luồng này. Migration [0026](../migrations/0026_chat_lesson_context.sql) lưu ngữ cảnh của câu hỏi để sửa hoặc tạo lại, đồng thời lưu dẫn chứng cho câu trả lời để đọc lại từ lịch sử. Liên kết giao diện dùng `?step=` bắt đầu từ 1.

Worker gửi bước hiện tại cùng tối đa ba bước liên quan trong cùng kỳ thi và cấp độ. Ví dụ, hỏi trong một bài Goethe A2 sẽ chỉ lấy thêm các bước Goethe A2 dù cả A1 và A2 thuộc track tiếng Đức. Mỗi bước có một mã theo lượt. Khi model trả nhiều mã hợp lệ, Chat lưu và hiển thị từng liên kết. Các tin nhắn đã lưu một nguồn từ bản trước vẫn mở được. Rubric cần kiểm đoạn được dẫn có thực sự chứng minh phát biểu.

Với nguồn cá nhân đã bị xoá hoặc mất quyền truy xuất, hiển thị nguồn không còn khả dụng. Xử lý riêng vòng đời dữ liệu của các bản chụp cũ trong `brain_runs`, vì xóa tài liệu gốc hiện không xóa các lượt chạy đã lưu.

### 2. Lập chỉ mục theo bước cho khóa học trong D1

- Migration `0027_lesson_step_search.sql` tạo FTS5 và `0028_lesson_step_courses.sql` mở rộng phạm vi. Trigger trên `learn_lessons` cập nhật chỉ mục trong cùng thao tác thêm, sửa hoặc xóa bài. Mỗi hàng được xác định bằng ID bài và vị trí bước. Lần seed giống hệt và thay đổi chỉ ở phần quiz giữ nguyên các hàng tìm kiếm.
- Nguồn được lập chỉ mục gồm tên bài, tên bước, đoạn giảng và ý chính. Quiz, lời giải quiz và bài làm cá nhân nằm ngoài chỉ mục. Tìm kiếm lọc phạm vi trước khi lấy kết quả, chấm BM25 với trọng số cao hơn cho tên bước và giới hạn hai kết quả mỗi bài. Chỉ mục hỗ trợ tiếng Việt, Đức, Pháp và pinyin có hoặc không dấu. Từ khóa chữ Hán có thể tìm bên trong một câu không có dấu cách. Đoạn xem trước và dữ liệu gửi vào Chat lấy từ bản gốc. [FTS5](https://www.sqlite.org/fts5.html), [D1 SQL](https://developers.cloudflare.com/d1/sql-api/sql-statements/)
- Trang **Bài học** gọi `GET /api/learn/search?q=…&track=de|en|fr|zh`. Bỏ `track` để tìm cả bốn track. Kết quả mở đúng bước qua `?step=`. Nếu Chat gặp lỗi tìm kiếm, bước đang mở vẫn được lấy trực tiếp từ D1.

### 3. Đo chất lượng trước khi mở rộng vector sang curriculum

- Thêm ca có đáp án nguồn chuẩn cho từng ngôn ngữ, câu hỏi tiếp nối, tên gần giống giữa các track, tài liệu bị sửa hoặc xóa, và câu thiếu dữ kiện. Đo `Recall@5`, `MRR@5`, tỷ lệ dẫn đúng đoạn và tỷ lệ trả lời đúng khi thiếu nguồn. Cùng một bộ câu đo từ khóa hiện tại, FTS theo bước và phương án hybrid.
- Theo dõi p95 retrieval, p95 toàn lượt, token, lỗi provider, tỷ lệ fallback, tỷ lệ không tìm thấy nguồn và lệnh ghi D1 khi seed/retry. Lưu mã và số liệu cần cho vận hành. Nội dung cá nhân chỉ đi vào bộ đánh giá qua luồng đồng ý đánh giá hiện có. Với một cấu hình model, dùng lại gate và rubric của dự án. [Quy trình đánh giá](chat-quality-evaluation.md).
- Nếu FTS theo bước vẫn bỏ sót câu diễn đạt lại hoặc câu hỏi khác ngôn ngữ với bài, thử Vectorize cho một track với dữ liệu khóa học đã duyệt. Dùng namespace hoặc index riêng, khóa gồm ID đoạn và phiên bản, đồng thời xác thực ứng viên qua D1. Giữ kho cá nhân theo consent riêng. Mở rộng sau khi đo được mức cải thiện về tìm đúng nguồn và độ trễ phù hợp.

Các bước sau có thể mở rộng chỉ mục sang tài liệu thư viện và kết hợp tìm theo concept sau khi đo chất lượng trên các truy vấn thật.
