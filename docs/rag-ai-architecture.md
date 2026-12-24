# Kiến trúc AI và RAG của Learning OS

## Trạng thái triển khai

Learning OS đã có RAG. Chat và Second Brain tìm nguồn trong dữ liệu học, chọn trích đoạn rồi đưa vào ngữ cảnh trước khi gọi model. Bản phát hành 05/12/2026 ghi nhận semantic search đã được triển khai với công tắc mặc định tắt. Workflow trên `main` ngày 24/12/2026 xác nhận bước deploy Worker và migration D1 thành công. Trạng thái consent, độ phủ chỉ mục và khả năng gọi model của workspace production hiện tại cần kiểm tra trong phiên đã xác thực. [Bản phát hành semantic search](releases/2026-12-05-semantic.md), [workflow deploy](https://github.com/duan-n2d/learning-os/actions/runs/51570903844).

| Thành phần | Đang có trong mã nguồn | Giới hạn liên quan đến bài giảng mới |
| --- | --- | --- |
| Nội dung khóa học | YAML bài giảng và Markdown thư viện được seed vào D1. `searchLearning` tìm theo từ khóa, alias và liên kết concept đã duyệt, rồi mở rộng graph tối đa một bước. | Phần bài giảng nối nội dung nhiều bước trước khi tìm bằng `instr`. Xếp hạng ưu tiên concept và loại nguồn, với mức phân biệt hạn chế giữa các bài cùng chủ đề. [Seed](../scripts/seed.mjs), [truy xuất khóa học](../worker/learning.ts) |
| Kho cá nhân | D1 lưu phiên bản và đoạn văn. FTS5/BM25 tìm từ khóa. Khi có consent, Workers AI tạo embedding BGE-M3 và Vectorize trả ứng viên để hợp nhất thứ hạng với FTS. Worker đọc lại D1 để xác thực phiên bản, track và điều kiện kiểm duyệt. | Vectorize hiện phục vụ kho cá nhân. Chế độ local của Second Brain dùng từ khóa và concept, với endpoint model do người vận hành cấu hình. [Kho cá nhân](../worker/knowledge.ts), [semantic search](../worker/semantic.ts), [Second Brain](../worker/brain.ts) |
| Chat và dẫn chứng | Chat trong bước học Goethe A1 và IELTS dùng ID bài, chỉ số bước và lịch sử cùng bài. Worker đọc đúng bước từ D1 và tạo liên kết dẫn chứng khi model đánh dấu đã dùng bước đó. Chat chung vẫn tìm kho cá nhân và tài liệu học. Second Brain lưu mã nguồn và đoạn trích trong lượt chạy. | Truy xuất theo bước hiện dùng trực tiếp bước đang mở. Chỉ mục tìm theo bước cho toàn khóa và kiểm chứng nội dung dẫn nguồn vẫn là phần tiếp theo. [Chat Worker](../worker/chat.ts), [giao diện Chat](../src/components/ChatBubble.tsx) |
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

Bản triển khai đầu tiên bật nút **Hỏi AI về bước này** trong các bài có ID `de/goethe-a1-…` và `en/ielts-…`. Request gửi `lesson_context: { lesson_id, step_index }` với chỉ số bắt đầu từ 0. Worker kiểm tra phạm vi và đọc bước từ D1. Nội dung quiz không được đưa vào luồng này. Migration [0026](../migrations/0026_chat_lesson_context.sql) lưu ngữ cảnh của câu hỏi để sửa hoặc tạo lại, đồng thời lưu dẫn chứng cho câu trả lời để đọc lại từ lịch sử. Liên kết giao diện dùng `?step=` bắt đầu từ 1.

Khi mở rộng sang truy xuất nhiều đoạn, dùng một kiểu bằng chứng chung cho Chat và Second Brain với `source_type`, `source_id`, phiên bản hoặc hash nội dung, `section` và `href`. Worker cấp và kiểm mã theo từng lượt. Khi cần tìm ngoài bước đang mở, dùng lượt hỏi gần nhất để giải quy chiếu và chỉ thêm các đoạn cùng phạm vi. Rubric cần kiểm đoạn được dẫn có thực sự chứng minh phát biểu.

Với nguồn cá nhân đã bị xoá hoặc mất quyền truy xuất, hiển thị nguồn không còn khả dụng. Xử lý riêng vòng đời dữ liệu của các bản chụp cũ trong `brain_runs`, vì xóa tài liệu gốc hiện không xóa các lượt chạy đã lưu.

### 2. Lập chỉ mục theo bước cho khóa học trong D1

- Bắt đầu với bài giảng và bài thư viện. Chia bài giảng theo `steps`, bài thư viện theo mục, giữ tiêu đề, track, chủ đề, khóa đoạn ổn định và hash. Giữ nguyên đường dẫn mở bài, thêm đích tới bước nếu giao diện hỗ trợ. Chỉ lập chỉ mục phần được phép dùng làm tài liệu. Lời giải trong luồng đọc và giải thích sau khi nộp bài cần phạm vi riêng để tránh lộ đáp án trong bài kiểm tra đang làm.
- Tạo chỉ mục FTS5 riêng cho curriculum, đồng bộ bằng `scripts/seed.mjs`. Upsert theo hash và loại đoạn bị gỡ trong cùng đợt seed. Thử lại seed và kiểm tra replay không ghi lại các đoạn giống hệt. Rollout bằng cờ cấu hình, giữ đường tìm kiếm hiện tại làm fallback trong lúc backfill.
- Lọc track và quyền sử dụng trước khi chọn top-k. Ưu tiên bài đang mở, sau đó hợp nhất thứ hạng FTS và concept. Giới hạn số trích đoạn mỗi bài để nhiều bài cùng dạng không chiếm toàn bộ ngữ cảnh. Với tiếng Việt, thử truy vấn có dấu và không dấu. Với tiếng Trung, đo các truy vấn chữ Hán và pinyin riêng để chọn cách lập chỉ mục phù hợp.

### 3. Đo chất lượng trước khi mở rộng vector sang curriculum

- Thêm ca có đáp án nguồn chuẩn cho từng ngôn ngữ, câu hỏi tiếp nối, tên gần giống giữa các track, tài liệu bị sửa hoặc xóa, và câu thiếu dữ kiện. Đo `Recall@5`, `MRR@5`, tỷ lệ dẫn đúng đoạn và tỷ lệ trả lời đúng khi thiếu nguồn. Cùng một bộ câu đo từ khóa hiện tại, FTS theo bước và phương án hybrid.
- Theo dõi p95 retrieval, p95 toàn lượt, token, lỗi provider, tỷ lệ fallback, tỷ lệ không tìm thấy nguồn và lệnh ghi D1 khi seed/retry. Lưu mã và số liệu cần cho vận hành. Nội dung cá nhân chỉ đi vào bộ đánh giá qua luồng đồng ý đánh giá hiện có. Với một cấu hình model, dùng lại gate và rubric của dự án. [Quy trình đánh giá](chat-quality-evaluation.md).
- Nếu FTS theo bước vẫn bỏ sót câu diễn đạt lại hoặc câu hỏi khác ngôn ngữ với bài, thử Vectorize cho một track với dữ liệu khóa học đã duyệt. Dùng namespace hoặc index riêng, khóa gồm ID đoạn và phiên bản, đồng thời xác thực ứng viên qua D1. Giữ kho cá nhân theo consent riêng. Mở rộng sau khi đo được mức cải thiện về tìm đúng nguồn và độ trễ phù hợp.

Phạm vi đầu tiên là Chat tại màn hình Learn cho Goethe A1 và IELTS. Nó dùng lại Worker, D1 và AI adapter, kiểm được câu hỏi tiếp nối và nguồn tới đúng bước trước khi đầu tư vào lập chỉ mục vector cho toàn bộ khóa học.
