# learning-os

[English](README.md) · **Tiếng Việt**

Bàn học cá nhân chạy trên web: mỗi tối mở ra là biết nên ôn gì, học gì, trong bao lâu.
Học ngoại ngữ (Anh, Pháp, Trung), kiến thức data engineering và ôn chứng chỉ Databricks, với:

- **Hôm nay**: app tự xếp kế hoạch tối nay (ôn thẻ đến hạn → bài tiếp theo của lộ trình → test ngắn domain yếu nhất) và ước tính số phút.
- **Phiên học tập trung** 25 phút: hướng dẫn bài, link tài liệu, ô ghi nhanh tự lưu.
- **Lộ trình** chương–bài cho từng track, đánh dấu đang học / đã nắm.
- **Ghi chú** dài, gắn với bài học; nhờ AI tạo thẻ từ ghi chú.
- **Ôn tập** flashcard theo FSRS-7, đọc to, chữ Hán trong ô 田, pinyin, IPA, âm Hán Việt.
- **Test ngắn** (chấm từng câu) và **thi thử** có giờ theo blueprint của kỳ thi; câu sai tự thành thẻ ôn; AI chấm bài viết.
- **Nhìn lại tuần**: thời khoá biểu số phút theo môn và ba câu hỏi phản tư.

Kế hoạch: [docs/PLAN.md](docs/PLAN.md) · Thiết kế: [docs/DESIGN.md](docs/DESIGN.md) · API: [docs/API.md](docs/API.md) · Soạn nội dung: [content/README.md](content/README.md)

## Kiến trúc (toàn bộ dùng gói miễn phí)

| Phần | Dùng |
|---|---|
| Giao diện | React 19 + Vite, CSS thuần theo token |
| API | Cloudflare Worker (Hono), phục vụ luôn file tĩnh |
| Database | Cloudflare D1 (SQLite) |
| AI | Gemini / Groq / OpenRouter (free tier, có key thì dùng) → Workers AI (không cần key); lỗi thì tự chuyển nhà cung cấp |
| Backup | GitHub Actions hằng tuần → Hugging Face dataset private |

## Chạy trên máy

Cần Node 22+.

```bash
npm install
cp .dev.vars.example .dev.vars        # đặt APP_TOKEN, tuỳ chọn GEMINI_API_KEY / GROQ_API_KEY
npm run db:migrate:local
npm run seed:local
npm run dev                           # API :8787 + giao diện Vite
```

Mở địa chỉ Vite in ra, nhập `APP_TOKEN` trong `.dev.vars`.
Chế độ local không có Workers AI (cần đăng nhập Cloudflare); AI chạy nếu có key Gemini/Groq/OpenRouter. Muốn thử Workers AI: `npx wrangler login` rồi `npm run dev:remote-ai`.

Kiểm tra: `npm run typecheck`, `npm run validate` (kiểm tra YAML nội dung), `npm run build`.

## Deploy lên Cloudflare

1. `npx wrangler login`
2. `npx wrangler d1 create learning_os` → chép `database_id` vào `wrangler.jsonc` (mục `d1_databases` ở trên cùng).
3. `npx wrangler secret put APP_TOKEN` (chuỗi dài, ngẫu nhiên — đây là mật khẩu vào app).
   Tuỳ chọn: `npx wrangler secret put GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY` (+ đặt `OPENROUTER_MODEL` trong `vars`).
4. `npm run build && npm run deploy:full` (migrate, nạp nội dung, deploy Worker).

Deploy tự động: thêm secrets `CLOUDFLARE_API_TOKEN` (quyền Workers Scripts + D1 Edit) và `CLOUDFLARE_ACCOUNT_ID` vào repo GitHub;
mỗi lần push `main`, workflow [deploy.yml](.github/workflows/deploy.yml) kiểm tra nội dung, typecheck, build, rồi migrate, nạp nội dung và deploy.
Chưa có `CLOUDFLARE_API_TOKEN` thì bước deploy được bỏ qua, chỉ chạy phần kiểm tra.

Muốn đăng nhập bằng email thay vì token: bật Cloudflare Access (free tới 50 người) cho domain của Worker.

### Backup sang Hugging Face (tuỳ chọn)
Đặt repository variable `BACKUP_ENABLED=true` và secrets `APP_URL`, `APP_TOKEN`, `HF_TOKEN` (quyền write), `HF_DATASET` (vd `ten-ban/learning-os-backup`).
Workflow [backup.yml](.github/workflows/backup.yml) chạy mỗi thứ Hai 03:00 giờ Việt Nam, tạo dataset **private** nếu chưa có và từ chối upload nếu dataset đang public.
Khôi phục: gửi file JSON tới `POST /api/import`.

### Key AI miễn phí
Cách dễ nhất: mở **Cài đặt** trong app, dán key Gemini (https://aistudio.google.com/apikey) hoặc Groq (https://console.groq.com/keys), bấm **Kiểm tra**.
Key được mã hoá AES-GCM (khoá suy ra từ `APP_TOKEN`) trước khi lưu vào D1, không bao giờ trả về trình duyệt và không có trong file export/backup.
Đổi `APP_TOKEN` thì key cũ không giải mã được nữa: nhập lại key.
Cũng có thể đặt bằng `wrangler secret put GEMINI_API_KEY`; key nhập trong app được ưu tiên.

### Model AI
Đặt trong `vars` của `wrangler.jsonc`: `GEMINI_MODEL` (mặc định `gemini-flash-latest`), `GROQ_MODEL` (`openai/gpt-oss-120b`),
`WORKERS_AI_MODEL` (`@cf/google/gemma-4-26b-a4b-it`), thứ tự thử `AI_PROVIDERS`. Nhà cung cấp hay đổi/ngừng model miễn phí: khi AI báo lỗi, xem `GET /api/ai/status` và cập nhật tên model.

## Thêm nội dung
Viết YAML trong `content/tracks/<track>/` (xem [content/README.md](content/README.md)), chạy `npm run validate`, rồi `npm run seed:local` hoặc push lên `main`.
Thẻ và câu hỏi do bạn hoặc AI thêm trong app nằm trong D1, không bị ghi đè khi nạp lại nội dung.

Câu hỏi chứng chỉ trong repo là câu tự soạn theo đề cương công khai, không phải đề thi thật. Tỷ trọng domain và điểm đạt của Databricks cần đối chiếu với exam guide chính thức hiện hành.

## Giấy phép
[MIT](LICENSE) cho code và nội dung.
Font giữ giấy phép riêng (SIL Open Font License 1.1, văn bản trong [public/fonts/](public/fonts/)):
"Vo Text" là bản subset của Andika (SIL), đổi tên vì "Andika" là Reserved Font Name; LXGW WenKai Screen dùng nguyên bản cho web.
