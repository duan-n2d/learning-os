# Luồng xử lý theo thao tác người dùng

Tài liệu này mô tả **code đang chạy** ở commit hiện hành. Nó phân biệt thao tác đọc, thao tác ghi D1 và công việc chạy nền. Các đề xuất giáo trình trong báo cáo review chỉ xuất hiện trong app sau khi được phát hành và seed có chủ đích.

## Một request đi qua đâu?

```mermaid
flowchart LR
    U[Người học] --> UI[React SPA]
    UI -->|GET hoặc ghi, Bearer APP_TOKEN| W[Hono Worker /api]
    W -->|đọc/ghi| D1[(D1)]
    W -->|tác vụ AI có cấu hình| AI[Gemini / Groq / OpenRouter / Workers AI]
    W -->|job chỉ mang ID| Q[Cloudflare Queue]
    Q -->|lấy URL, tạo embedding hoặc dọn index| W
    W -->|embedding khi đã bật| V[(Vectorize)]
    SRC[content/ YAML + Markdown] -->|validate + seed được yêu cầu| D1
```

Trình duyệt tải màn hình theo route và gọi API. Worker kiểm `APP_TOKEN` trước mọi API trừ `/api/health`, rồi kiểm trạng thái D1. GET đủ điều kiện được cache ngắn trong **tab trình duyệt**; thao tác ghi làm mất hiệu lực cache. Worker không tự chạy model cho mọi lượt xem trang. [Mã route](../worker/index.ts), [API client](../src/lib/api.ts), [cấu hình binding](../wrangler.jsonc).

| Người dùng trigger | Quy trình chính | Dữ liệu/hiệu ứng |
|---|---|---|
| Mở **Hôm nay** (`GET /api/today`) | Đọc thẻ đến hạn và giới hạn thẻ mới; chọn bài tiếp theo theo mục tiêu/lần học; chọn domain yếu cho test ngắn; ước lượng phút và đọc phiên còn mở. | Chỉ đọc D1; kế hoạch được tính khi mở, chưa tự tạo lịch học cố định. [plan.ts](../worker/plan.ts) |
| Mở **track/lộ trình** | Đọc track, chapter, lesson, trạng thái tiến độ; khi đánh dấu bài, API kiểm trạng thái rồi cập nhật `lesson_progress`. | Tiến độ nằm trong D1. Bài được đánh dấu hoàn tất không đồng nghĩa đã qua checkpoint/bài thi. [plan.ts](../worker/plan.ts) |
| Bắt đầu/kết thúc **Focus** | Tạo `focus_sessions`, đọc guide/link và ghi chú liên quan; kéo dài hoặc kết thúc phiên qua API. | Thời gian phiên được lưu vào D1 để tổng hợp hoạt động. [plan.ts](../worker/plan.ts) |
| Mở/hoàn thành **bài học từng bước** | Đọc `learn_lessons` với các bước/sơ đồ/check; xác nhận hoàn thành gọi API progress. | Sơ đồ SVG được render ở trình duyệt; `learn_progress` lưu trong D1. [learn.ts](../worker/learn.ts) |
| Đọc **Thư viện/Concept** | Tìm hoặc mở Markdown, mục lục, concept liên quan; đánh dấu đã đọc bằng API riêng. | Bài và liên kết đã seed nằm trong D1; hành động đánh dấu đọc mới ghi tiến độ. [library.ts](../worker/library.ts), [concepts.ts](../worker/concepts.ts) |
| Viết **ghi chú** / đặt mục tiêu / nhìn lại tuần | Mở và sửa bản ghi qua các API tương ứng; Today/Week đọc lại dữ liệu này. | Ghi chú, mục tiêu và phản tư lưu trong D1. [plan.ts](../worker/plan.ts) |
| Xem **dashboard cá nhân trong Nhìn lại** | Đếm câu khách quan đã nộp và chấm, lượt ôn tự đánh giá nhớ/quên của tuần chọn; so với tuần trước và hiển thị khái niệm cần ôn ở trạng thái hiện tại. | Chỉ đọc kết quả đã lưu, không suy ra năng lực từ phút học. Các bài viết AI và nội dung chưa liên kết được ghi rõ là ngoài phép đo này. [plan.ts](../worker/plan.ts), [Week.tsx](../src/screens/Week.tsx) |
| Chấm **thẻ ôn** | Lấy queue thẻ đến hạn/mới; khi chọn mức nhớ, FSRS-7 tính lịch kế tiếp. | Ghi `card_state` và `review_log`; thẻ nguồn bị tạm ngừng không vào queue. [srs.ts](../worker/srs.ts) |
| Mở **5 từ mới** | Chọn thẻ từ vựng ngôn ngữ đến hạn trước rồi tới thẻ mới; loại thẻ câu làm sai khỏi phiên từ vựng. | Thẻ câu làm sai vẫn nằm trong Ôn tập và có thể được lên lịch bằng FSRS; câu hỏi và lựa chọn được giữ xuống dòng trong thẻ ôn. [words.ts](../worker/words.ts), [Review.tsx](../src/screens/Review.tsx) |
| Làm **test ngắn / thi thử** | Tạo đề từ bank hợp lệ, cố định ID/câu/đáp án theo snapshot; lưu câu trả lời; test ngắn chấm từng câu, thi thử chấm khi nộp. | `exams`/`exam_answers` và điểm nằm trong D1; câu khách quan sai có thể tạo thẻ “Lỗi sai”; câu viết có thể gọi AI chấm. [exam.ts](../worker/exam.ts) |
| Mở **khái niệm cần ôn** rồi làm test riêng | Câu sai đã nộp liên kết đến concept; trang concept liệt kê bài học và chỉ tạo test từ câu khách quan còn hiệu lực được gắn trực tiếp với concept trong track đã chọn. | Bài mới lưu trong `exams`; khi nộp, bằng chứng concept được tính lại từ câu trả lời và lượt ôn. Nếu chưa có câu liên kết, giao diện nói rõ và không tạo đề thay thế. [concepts.ts](../worker/concepts.ts), [exam.ts](../worker/exam.ts) |
| **Viết lại đề tự luận** | Từ kết quả bài viết, tạo một test ngắn chứa đúng câu viết còn hiệu lực và xem tối đa năm bản đã nộp của cùng đề. | Dùng bảng `exams`/`exam_answers` hiện có để giữ các bản và điểm nội bộ; điểm AI không phải band chính thức. [exam.ts](../worker/exam.ts) |
| **Nhập nội dung** CSV/YAML/JSON/Markdown | Preview parse và kiểm lỗi trước; xác nhận mới tạo batch upload, deck/thẻ/câu/bài phù hợp. | Nội dung nhập có `source` riêng trong D1; có thể xóa theo lượt. [uploads.ts](../worker/uploads.ts) |
| **Thêm/sửa nguồn trong Kho** | Kiểm nội dung, chống trùng hash và revision cũ, kiểm duyệt nội dung; xác nhận mới ghi source, revision, chunk và FTS5 qua trigger. | Nguồn chỉ tìm được sau khi lưu/được duyệt; mỗi sửa tạo revision mới. Nếu semantic đang bật, tạo job cập nhật vector. [knowledge.ts](../worker/knowledge.ts), [content-policy.ts](../worker/content-policy.ts) |
| **Nhập từ URL** | Kiểm host HTTPS chính xác, giới hạn lượt và tạo job `queued`; Queue tải có kiểm redirect, size/type và trích HTML/text tĩnh; trả **bản nháp** để xem/sửa. | Chưa thành nguồn tìm kiếm khi mới tải. Khi bấm lưu, kiểm duyệt nội dung rồi ghi source/revision/chunk; job đổi `saved`. Retry/cron sửa job mắc kẹt. [knowledge-import.ts](../worker/knowledge-import.ts), [knowledge-fetch.ts](../worker/knowledge-fetch.ts) |
| Hiển thị **ảnh của nguồn URL** | Markdown có URL ảnh được phục vụ qua proxy sau khi kiểm host, redirect, MIME, byte và kích thước; trình duyệt nhận ảnh cùng origin. | Ảnh không được đưa cho LLM dưới dạng pixel/OCR; proxy có giới hạn lượt và cache ngắn. [knowledge-images.ts](../worker/knowledge-images.ts) |
| Bật **tìm kiếm ngữ nghĩa** | Cần xác nhận gửi nguồn cá nhân tới embedding cloud; lập job từng nguồn. Queue tạo embedding, upsert vào Vectorize rồi kiểm khả năng truy vấn; bản cũ/xóa được dọn qua journal. | D1 giữ trạng thái job/ID; Vectorize giữ vector. Khi tìm, ghép kết quả từ khóa và vector, kiểm lại revision/track/safety trong D1; lỗi cloud quay về tìm từ khóa. Tắt semantic thì không dùng embedding để tìm. [semantic.ts](../worker/semantic.ts) |
| **Phân tích liên kết concept/graph** cho một nguồn | Chọn local hoặc xác nhận cloud; model chỉ đề xuất concept/quan hệ với trích dẫn nguyên văn từ chunk. Server kiểm quote, revision và ID; người dùng chọn rồi bấm duyệt. | Chỉ sau duyệt mới ghi concept/link/edge trong D1. Tài liệu sửa revision làm liên kết cũ không còn là chứng cứ hiện hành. Đây là graph trong app, không phải máy chủ MCP. [knowledge-graph.ts](../worker/knowledge-graph.ts) |
| Hỏi **trợ lý học tập (agent)** | Tìm nguồn cá nhân và tài liệu học; model chọn tối đa ba lượt hành động trong tập tool **chỉ đọc** (tìm, mở nguồn đã tìm, xem tiến độ/gợi ý ôn), rồi trả lời kèm nguồn và trace. | Lưu câu hỏi, đáp án, bằng chứng và trace trong `brain_runs`; không tự sửa thẻ, lịch, điểm hay chạy SQL/URL tùy ý. Local mode chỉ dùng endpoint do operator cấu hình và tìm từ khóa. [brain.ts](../worker/brain.ts) |
| **Hỏi AI trong chat** | Tìm nguồn Kho, bài học/Concept liên quan, thêm lịch sử gần đây/tóm tắt, gọi provider đã cấu hình theo thứ tự retry/fallback. | Ghi câu hỏi và câu trả lời vào `chat_messages`; bản trả lời lưu provider/model/prompt version/latency. Sửa hoặc tạo lại sẽ thay các câu trả lời phía sau. [chat.ts](../worker/chat.ts), [ai.ts](../worker/ai.ts) |
| **Đánh giá câu chat** 👍/👎 | Chọn lý do; ô đồng ý dùng cho đánh giá model là lựa chọn riêng, mặc định tắt. | Một bản ghi `chat_feedback` được thêm/cập nhật; không tự gửi chat sang nơi khác. Chỉ các lượt đã đồng ý mới được lấy mẫu cho chấm chất lượng thủ công. [quy trình đánh giá](chat-quality-evaluation.md) |
| Tạo **thẻ/bài học từ AI** | Yêu cầu rõ ràng từ note, bài thư viện hoặc chat; Worker gọi model, kiểm kết quả và lưu mục do người dùng yêu cầu. | Mục tạo ra nằm trong D1, tách với source curriculum; việc chỉ hỏi AI không tự thêm nội dung. [ai.ts](../worker/ai.ts), [chat.ts](../worker/chat.ts) |
| Xem **mức tải D1/Cài đặt AI** | Status D1 dùng Cloudflare Analytics nếu có token riêng, cache kết quả; Settings chỉ trả gợi ý key, thử provider bằng request ngắn. | Cảnh báo `normal`/`warning`/`critical`/`exceeded` dựa trên tỷ lệ 80/95/100%; nếu không có số liệu thì hiển thị `unknown`. Key nhập trong app được mã hóa trước khi lưu D1. [d1-usage.ts](../worker/d1-usage.ts), [ai.ts](../worker/ai.ts) |

## Luồng nền và phát hành

- **Queue/cron:** Queue nhận ID job nhập URL hoặc ID nguồn cần cập nhật vector, không chứa toàn văn tài liệu. Cron mỗi 5 phút gọi phục hồi job còn pending. Khi `D1_WRITE_MODE=read-only`, tạm dừng nền hoặc phát hiện quota D1, Worker trì hoãn ghi/retry; lỗi quota trả 503 để trình duyệt giữ bản nháp. [storage-pressure.ts](../worker/storage-pressure.ts), [d1-resilience.md](d1-resilience.md).
- **Nội dung từ Git:** `content/` → `npm run validate`/`content:check` → `seed.mjs` → D1. Push `main` chạy kiểm thử, migration và deploy nếu có token Cloudflare; **không seed mặc định**. Seed production chỉ khi chạy lệnh riêng hoặc bật `seed_content` trong workflow thủ công. Source chưa commit/seed không tự xuất hiện trong app. [deploy.yml](../.github/workflows/deploy.yml).
- **Backup:** Workflow hằng tuần chỉ chạy khi bật `BACKUP_ENABLED`; lấy JSON export của app rồi ghi vào dataset Hugging Face private. Nó không thay thế snapshot D1 đầy đủ hoặc tự động kiểm tra restore. [backup.yml](../.github/workflows/backup.yml).

## Ranh giới hiện tại

App là workspace dùng chung một `APP_TOKEN`, chưa có tài khoản và phân quyền từng người. Graph concept là liên kết đã duyệt trong D1; MCP/Cypher có trong **bài học và bài thực hành**, chưa là giao thức hoặc Neo4j trong runtime app. RAG hiện kết hợp nguồn Kho, tài liệu học và concept; semantic chỉ áp dụng cho nguồn cá nhân khi đã bật. Model có thể sai, vì vậy nguồn/trace và feedback giúp kiểm tra, chưa phải bảo chứng chất lượng.
