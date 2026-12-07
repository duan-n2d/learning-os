# learning-os

[English](README.md) · **Tiếng Việt**

Bàn học cá nhân chạy trên web: mỗi tối mở ra là biết nên ôn gì, học gì, trong bao lâu.
Repo có mười track: Anh, Pháp, Trung, Đức, AI engineering, data engineering, Databricks, Microsoft Fabric DP-600, Kafka và thiết kế hệ thống. Nội dung được review và phát hành theo từng batch; có track trong repo không đồng nghĩa toàn bộ giáo trình đã nghiệm thu.

- **Hôm nay**: app tự xếp kế hoạch tối nay (ôn thẻ đến hạn → bài tiếp theo của lộ trình → test ngắn domain yếu nhất) và ước tính số phút.
- **Phiên học tập trung** 25 phút: hướng dẫn bài, link tài liệu, ô ghi nhanh tự lưu.
- **Lộ trình** chương–bài cho từng track, đánh dấu đang học / đã nắm.
- **Bài học từng bước**: giải thích, sơ đồ SVG tương tác và câu kiểm tra ngắn; tách riêng với guide trong lộ trình và bài đọc.
- **Thư viện**: bài Markdown, tìm kiếm, mục lục, trạng thái đã đọc và tạo thẻ bằng AI. Bài data engineering có thể đồng bộ từ learning-data-platform.
- **Khái niệm dùng chung**: định nghĩa, kiến thức tiên quyết và liên kết giữa các track, lưu trong registry và D1.
- **Ghi chú** dài, gắn với bài học; nhờ AI tạo thẻ từ ghi chú.
- **Ôn tập** flashcard theo FSRS-7, đọc to, chữ Hán trong ô 田, pinyin, IPA, âm Hán Việt.
- **Test ngắn** (chấm từng câu) và **thi thử** có giờ theo blueprint của kỳ thi; câu sai tự thành thẻ ôn; AI chấm bài viết.
- **Nhìn lại tuần**: thời khoá biểu số phút theo môn và ba câu hỏi phản tư.
- **Hỏi AI**: trang hội thoại và khung chat nổi, lịch sử có phân trang, sửa/tạo lại/đánh giá câu trả lời, lưu thành thẻ hoặc bài đọc. Trợ lý có thể dùng bài đọc và khái niệm tìm theo từ khóa trong track đã chọn.
- **Nhập nội dung**: xem trước CSV/YAML/JSON/Markdown rồi nhập vào app; quản lý nội dung theo từng lần tải lên.

Kiến trúc: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · **[Từng thao tác và quy trình xử lý](docs/FEATURE_FLOWS.md)** · Kế hoạch: [docs/PLAN.md](docs/PLAN.md) · Thiết kế: [docs/DESIGN.md](docs/DESIGN.md) · API: [docs/API.md](docs/API.md) · Soạn nội dung: [content/README.md](content/README.md)

## Ảnh minh họa giao diện (2026-12-05)

Ảnh chụp React UI thật ngày 2026-12-05, dùng API fixture với dữ liệu demo cố định. Ảnh ghi lại bản build ngày đó và có thể khác giao diện đang deploy. Số liệu học, tiến độ và hội thoại chỉ để minh họa; không chứa dữ liệu cá nhân hoặc câu trả lời từ lần gọi AI thật. [Script chụp và metadata](docs/screenshots/README.md).

![Hôm nay trên desktop: kế hoạch học, lộ trình và hoạt động tuần](docs/screenshots/today-desktop.png)

<details>
<summary>Mobile, bài học sơ đồ và trang Hỏi AI</summary>

<img src="docs/screenshots/today-mobile.png" width="320" alt="Hôm nay trên mobile với thanh điều hướng sáu mục" />

![Bài học từng bước với sơ đồ SVG ở dark mode](docs/screenshots/lesson-desktop.png)

![Trang Hỏi AI với hội thoại được ghi rõ là minh họa](docs/screenshots/chat-desktop.png)

</details>

## Kiến trúc

App gồm React SPA và API TypeScript trên Cloudflare. Node phục vụ phát triển/build/nạp nội dung; Rust CLI là công cụ audit local tùy chọn.

```mermaid
flowchart LR
    Browser["Trình duyệt · React SPA"] -->|file tĩnh| Assets["Workers Assets · dist/"]
    Browser -->|Bearer token · /api| Worker["Worker · Hono / TypeScript"]
    Worker --> D1["D1 · nội dung và dữ liệu học"]
    Worker --> AI["AI adapters · provider đã cấu hình"]
    Worker -->|ID job| Queue["Cloudflare Queue · nhập URL và vector"]
    Queue --> Worker
    Worker -->|semantic đã bật| Vectorize["Vectorize · embedding nguồn cá nhân"]
    Content["content/ · YAML và Markdown"] --> Seed["Node validate và seed"]
    Seed -->|local hoặc phát hành| D1
    Rust["Rust audit CLI tùy chọn"] -. đọc .-> Content
```

| Phần | Dùng |
|---|---|
| Giao diện | React 19, React Router, Vite, CSS token; tải từng màn hình và tải chat khi mở |
| API và assets | Hono Worker dưới `/api`; Workers Assets phục vụ SPA trong `dist/` cùng origin |
| Database | D1/SQLite lưu nội dung seed và người dùng tạo, FSRS-7, bài kiểm tra, tiến độ, ghi chú, chat và cài đặt |
| AI | Adapter phía server cho Gemini/Groq/OpenRouter/Workers AI; thử provider đã cấu hình theo thứ tự, có retry/fallback giới hạn |
| Request trình duyệt | Cache GET trong bộ nhớ có giới hạn, gộp request đang chờ; thao tác ghi và đổi xác thực làm mất hiệu lực cache |
| Nội dung | YAML/Markdown → Node validate/seed → D1; concept liên kết tài liệu dùng chung |
| Công cụ tùy chọn | Rust CLI audit chỉ đọc; Python cho kiểm chứng, chụp ảnh và backup |
| Backup | Bật riêng GitHub Action hằng tuần → Hugging Face dataset private, dùng JSON export của app |

Chat tìm nguồn Kho bằng từ khóa (có thể thêm semantic nếu đã bật), tìm tài liệu học bằng từ khóa và liên kết concept đã duyệt, rồi ghép lịch sử gần đây và bản tóm tắt. Đây là workspace một người học, bảo vệ bằng `APP_TOKEN`. Khả năng dùng và chi phí AI phụ thuộc model/provider/tài khoản; fallback hiện chưa cưỡng chế chế độ chỉ miễn phí. Xem [luồng dữ liệu](docs/ARCHITECTURE.md) và [các thay đổi hiệu năng](docs/performance.md).

### Khi dùng một tính năng, hệ thống làm gì?

| Thao tác | Xử lý chính | Lưu/ảnh hưởng |
|---|---|---|
| Mở **Hôm nay** | Đọc thẻ đến hạn, bài kế tiếp, domain kiểm tra yếu và ước tính phút. | Chỉ tính kế hoạch từ D1; chưa ghi phiên học. |
| Học **lộ trình/bài từng bước** | Tải guide, bài đọc, sơ đồ và checkpoint; khi đánh dấu xong mới gọi API tiến độ. | Ghi tiến độ bài vào D1. |
| **Ôn thẻ / thi thử** | FSRS-7 xếp lịch thẻ sau khi chấm; đề thi cố định câu, chấm theo loại câu và mốc. | Lưu lần ôn/điểm; câu khách quan sai có thể tạo thẻ lỗi. |
| **Thêm vào Kho** | Kiểm nội dung, chống trùng, tạo phiên bản và chia đoạn để tìm kiếm. | Sau khi xác nhận lưu mới có nguồn tìm được trong D1/FTS5. |
| **Nhập URL** | Kiểm host, Queue tải và trích bản nháp; bạn xem/sửa rồi duyệt lưu. | Bản nháp chưa vào Kho; nếu semantic đang bật, nền cập nhật Vectorize sau khi lưu. |
| **Gắn concept/graph** | AI đề xuất từ đoạn có dẫn chứng; bạn chọn liên kết để duyệt. | Chỉ liên kết được duyệt mới vào D1 và hỗ trợ tìm tài liệu liên quan. |
| **Hỏi AI / agent** | Tìm nguồn phù hợp, gửi ngữ cảnh cho model đã cấu hình; agent có các tool chỉ đọc và trace. | Chat/agent lưu lịch sử; không tự sửa điểm, thẻ hay lộ trình. Feedback là thao tác riêng. |
| Xem **mức tải D1** | Đọc số liệu Analytics nếu đã cấu hình token riêng và so ngưỡng. | Cảnh báo 80/95/100%; thiếu số liệu thì báo chưa biết, không suy ra còn quota. |

Xem [quy trình của từng tính năng](docs/FEATURE_FLOWS.md) để biết endpoint, Queue/cron, AI, nơi lưu và giới hạn cụ thể.

## Chạy trên máy

Cần **Node 24+** và npm. Rust là tùy chọn; Python dùng cho các kiểm tra Python, chụp screenshot và script backup.

```bash
npm ci
cp .dev.vars.example .dev.vars        # đặt APP_TOKEN, tuỳ chọn GEMINI_API_KEY / GROQ_API_KEY
npm run db:migrate:local
npm run seed:local
npm run dev                           # API :8787 + giao diện Vite
```

Mở địa chỉ Vite in ra, nhập `APP_TOKEN` trong `.dev.vars`.
Chế độ local không có Workers AI; AI có thể dùng key Gemini/Groq/OpenRouter. `npm run dev:remote-ai` dùng cấu hình Wrangler mặc định có AI binding: cần đăng nhập Cloudflare, build assets và khởi tạo D1 local tương ứng. Cấu hình này tách với `--env local`; xem [môi trường local](docs/ARCHITECTURE.md#local-environments).

Kiểm tra: `npm run validate`, `npm run content:check`, `npm run typecheck`, `python tests/question-retirement.py`, `npm run build`. Kiểm tra hồi quy cache/SQL: `npm run test:performance`.

## Deploy lên Cloudflare

1. `npx wrangler login`
2. `npx wrangler d1 create learning_os` → chép `database_id` vào `wrangler.jsonc` (mục `d1_databases` ở trên cùng).
3. `npx wrangler secret put APP_TOKEN` (chuỗi dài, ngẫu nhiên — đây là mật khẩu vào app).
   Tuỳ chọn: `npx wrangler secret put GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY` (+ đặt `OPENROUTER_MODEL` trong `vars`).
4. `npm run build && npm run deploy:full` (migrate, nạp nội dung, deploy Worker).

Deploy tự động: thêm secrets `CLOUDFLARE_API_TOKEN` (quyền Workers Scripts + D1 Edit) và `CLOUDFLARE_ACCOUNT_ID` vào repo GitHub;
mỗi lần push `main`, workflow [deploy.yml](.github/workflows/deploy.yml) kiểm tra nội dung, typecheck, build, rồi migrate và deploy **không seed mặc định**. Chỉ seed production khi chạy lệnh riêng hoặc bật `seed_content=true` trong workflow thủ công, sau khi rà nội dung và quota D1.
Chưa có `CLOUDFLARE_API_TOKEN` thì bước deploy được bỏ qua, chỉ chạy phần kiểm tra.

Cloudflare Access có thể thêm lớp kiểm soát bên ngoài. Worker hiện vẫn yêu cầu `APP_TOKEN`; Access không tự thay kiểm tra này hoặc tạo tài khoản học riêng trong code.

### Backup sang Hugging Face (tuỳ chọn)
Đặt repository variable `BACKUP_ENABLED=true` và secrets `APP_URL`, `APP_TOKEN`, `HF_TOKEN` (quyền write), `HF_DATASET` (vd `ten-ban/learning-os-backup`).
Workflow [backup.yml](.github/workflows/backup.yml) chạy mỗi thứ Hai 03:00 giờ Việt Nam, tạo dataset **private** nếu chưa có và từ chối upload nếu dataset đang public.
Khôi phục: gửi file JSON tới `POST /api/import`.

### Key nhà cung cấp AI
Mở **Cài đặt**, cấu hình key/model của provider được hỗ trợ, bấm **Kiểm tra**. Link đăng ký nằm trong màn hình này. Workers AI dùng binding của Worker thay key provider nhập trên trình duyệt.
Key được mã hoá AES-GCM (khoá suy ra từ `APP_TOKEN`) trước khi lưu vào D1; API cài đặt trả gợi ý, không trả giá trị key. JSON export và backup Hugging Face của app bỏ các hàng `ai_key_*`; bản xuất SQL toàn bộ D1 vẫn chứa trạng thái DB, gồm các hàng key đã mã hóa.
Đổi `APP_TOKEN` thì key cũ không giải mã được nữa: nhập lại key.
Cũng có thể đặt bằng `wrangler secret put GEMINI_API_KEY`; key nhập trong app được ưu tiên.

### Model AI
Đặt trong `vars` của `wrangler.jsonc`: `GEMINI_MODEL` (mặc định `gemini-flash-latest`), `GROQ_MODEL` (`openai/gpt-oss-120b`),
`WORKERS_AI_MODEL` (`@cf/google/gemma-4-26b-a4b-it`), thứ tự thử `AI_PROVIDERS`. Nhà cung cấp hay đổi/ngừng model miễn phí: khi AI báo lỗi, xem `GET /api/ai/status` và cập nhật tên model.

## Thêm nội dung
Viết YAML/Markdown trong `content/tracks/<track>/` cho deck, câu hỏi, path, library, learn và kế hoạch tháng; concept dùng chung nằm trong `content/concepts/`. Chạy `npm run validate`, `npm run content:check`, rồi thử bằng `npm run seed:local`.
Thẻ và câu hỏi do bạn hoặc AI thêm trong app nằm trong D1, không bị ghi đè khi nạp lại nội dung.

Phát hành theo batch: worktree local có thể chứa nội dung chưa đưa lên và ảnh QA. Kiểm ID suy từ nội dung, tính tương thích lựa chọn/đáp án và mapping retirement trước khi phát hành. Push `main` tự chạy kiểm tra, migration và deploy nếu có Cloudflare token; seed phải được yêu cầu riêng. [Các bản phát hành](docs/releases/) ghi phạm vi đã đưa lên.

Câu hỏi chứng chỉ trong repo là câu tự soạn theo đề cương công khai, không phải đề thi thật. Tỷ trọng domain và điểm đạt của Databricks cần đối chiếu với exam guide chính thức hiện hành.

## Giấy phép
[MIT](LICENSE) cho code và nội dung.
Font giữ giấy phép riêng (SIL Open Font License 1.1, văn bản trong [public/fonts/](public/fonts/)):
"Vo Text" là bản subset của Andika (SIL), đổi tên vì "Andika" là Reserved Font Name; LXGW WenKai Screen dùng nguyên bản cho web.
