# learning-os — Kế hoạch

Một web học cá nhân dùng mỗi ngày: ngoại ngữ (Anh, Pháp, Trung), tech stack, chứng chỉ.
Có flashcard ôn tập ngắt quãng (FSRS), bài test ngắn và bài thi dài có giờ, AI sinh nội dung và chấm bài.
Toàn bộ chạy trên gói miễn phí.

## 1. Kiến trúc

```
Trình duyệt (React SPA, PWA)
   │  fetch /api/*  (Bearer token)
   ▼
Cloudflare Worker (Hono)  ── phục vụ luôn file tĩnh của SPA
   ├── D1 (SQLite)          ← database chính
   ├── Workers AI binding   ← AI miễn phí (10.000 neurons/ngày)
   └── fetch → Gemini / Groq / OpenRouter (free tier, OpenAI-compatible)
GitHub Actions (tuần) → GET /api/export → Hugging Face private dataset (backup)
```

| Thành phần | Lựa chọn | Hạn mức free (kiểm tra lại trên trang Cloudflare) |
|---|---|---|
| Hosting + API | Cloudflare Workers + Static Assets | 100.000 request/ngày |
| Database | Cloudflare D1 | 5 GB, 5 triệu row đọc/ngày, 100.000 row ghi/ngày |
| AI mặc định | Workers AI | 10.000 neurons/ngày |
| AI thêm | Gemini API, Groq, OpenRouter `:free` | Theo từng nhà cung cấp |
| Backup | Hugging Face dataset (private) | Miễn phí |
| CI/CD | GitHub Actions | Miễn phí cho repo public; 2.000 phút/tháng cho private |

**Vì sao chọn D1 thay vì MongoDB Atlas / HF dataset làm DB chính:**
D1 nằm cùng chỗ với Worker (không cần driver TCP, không cần connection string), có SQL để thống kê theo domain và theo ngày,
và gói free đủ cho một người dùng nhiều năm. HF dataset hợp với vai trò backup/xuất dữ liệu hơn là DB đọc ghi liên tục.

## 2. Mô hình dữ liệu

| Bảng | Nội dung |
|---|---|
| `tracks` | Một lĩnh vực học: `language` / `tech` / `cert`, kèm blueprint bài thi dài (domain + trọng số) |
| `decks`, `cards` | Bộ thẻ và thẻ (mặt trước, mặt sau, ví dụ, phiên âm/pinyin, tag) |
| `card_state` | Trạng thái FSRS của từng thẻ (`due`, `state`, JSON đầy đủ của ts-fsrs) |
| `review_log` | Mỗi lần chấm thẻ (rating, thời gian) — để thống kê và tối ưu FSRS sau này |
| `questions` | Ngân hàng câu hỏi: `single`, `multi`, `text`, `essay`; theo domain và độ khó |
| `exams`, `exam_answers` | Mỗi bài test/thi, câu trả lời, điểm, nhận xét AI |
| `study_days` | Tổng hợp theo ngày (giờ Việt Nam) → streak, heatmap |
| `ai_log` | Mỗi lần gọi AI: nhà cung cấp, model, thành công hay lỗi |
| `settings` | Giới hạn thẻ mới/ngày, mục tiêu… |

## 3. Tính năng

### Flashcard
- Thuật toán FSRS (thư viện `ts-fsrs`), 4 mức: Again / Hard / Good / Easy, hiện trước khoảng ôn tiếp theo.
- Giới hạn thẻ mới mỗi ngày (mặc định 15), ôn thẻ đến hạn trước.
- Phát âm bằng Web Speech API (en-US, fr-FR, zh-CN), hiện phiên âm/pinyin.
- Phím tắt: Space lật thẻ, 1–4 chấm điểm.
- Nút "Hỏi AI" giải thích thẻ (ngữ pháp, cách dùng, mẹo nhớ).

### Bài test
| | Test ngắn | Thi dài (mô phỏng thi thật) |
|---|---|---|
| Số câu | 10 (chọn được) | Theo blueprint của track (vd 45 câu) |
| Thời gian | Không giới hạn | Có đồng hồ, hết giờ tự nộp |
| Phản hồi | Ngay sau mỗi câu | Chỉ sau khi nộp bài |
| Chọn câu | Ưu tiên câu chưa làm và câu từng sai | Phân bổ theo trọng số domain |
| Đáp án | — | Server không gửi đáp án xuống trình duyệt trước khi nộp |
| Kết quả | Điểm | Điểm, đạt/không đạt, điểm từng domain, xem lại từng câu |

- Loại câu: một đáp án, nhiều đáp án, điền đáp án (so khớp chuẩn hoá, sai thì AI chấm ngữ nghĩa), viết luận (AI chấm theo rubric, thang 10).
- Câu làm sai tự thành flashcard trong bộ "Lỗi sai · <track>".
- Đánh dấu câu để xem lại (flag) khi thi dài.

### AI
| Việc | Endpoint |
|---|---|
| Sinh flashcard theo chủ đề hoặc từ ghi chú | `POST /api/ai/cards` |
| Sinh câu hỏi trắc nghiệm theo domain + độ khó | `POST /api/ai/questions` |
| Giải thích thẻ / câu hỏi / vì sao trả lời sai | `POST /api/ai/explain` |
| Chấm câu điền và bài viết | Tự gọi khi nộp bài |

Chuỗi fallback theo `AI_PROVIDERS` (mặc định `gemini,groq,openrouter,workers`): nhà cung cấp nào chưa có key thì bỏ qua,
gọi lỗi thì chuyển sang nhà cung cấp tiếp theo. Workers AI luôn có sẵn, không cần key.
Model đặt bằng biến môi trường để đổi khi nhà cung cấp ngừng model cũ.

### Trang
| Đường dẫn | Mục đích |
|---|---|
| `/` Today | Streak, heatmap 20 tuần, số thẻ đến hạn theo track, nút bắt đầu |
| `/review` | Phiên ôn flashcard (lọc theo track được) |
| `/tracks`, `/tracks/:id` | Bộ thẻ, ngân hàng câu hỏi theo domain, độ chính xác theo domain, AI sinh nội dung, bắt đầu test |
| `/decks/:id` | Xem, thêm, sửa, xoá thẻ |
| `/exam/:id`, `/exam/:id/result` | Làm bài, xem kết quả |
| `/history` | Lịch sử bài test |
| `/settings` | Giới hạn thẻ mới, trạng thái AI, xuất JSON |

## 4. Bảo mật
- Một người dùng: secret `APP_TOKEN` (Worker secret). Trình duyệt lưu token, gửi qua header `Authorization`.
- Có thể đặt thêm Cloudflare Access (free tới 50 user) trước domain để đăng nhập bằng email.
- Key AI chỉ nằm trong Worker secrets, không bao giờ xuống trình duyệt.
- Câu hỏi chứng chỉ tự soạn theo đề cương công khai, không dùng đề thi rò rỉ (vi phạm NDA của kỳ thi).

## 5. Nội dung
Nội dung gốc viết bằng YAML trong `content/` (xem `content/README.md`), `npm run seed` đổ vào D1.
Thẻ/câu hỏi do AI sinh và do bạn tự thêm nằm trong D1, sao lưu qua `/api/export`.

Track khởi đầu: `en` (IELTS), `fr` (A1–A2), `zh` (HSK 1–2), `data-eng` (tech), `databricks-de` (chứng chỉ).

## 6. Lộ trình
| Giai đoạn | Nội dung | Trạng thái |
|---|---|---|
| M1 | Worker + D1 schema + auth + seed | Làm trong bản đầu |
| M2 | Flashcard FSRS, Today, streak/heatmap | Làm trong bản đầu |
| M3 | Test ngắn, thi dài có giờ, chấm, kết quả theo domain, lỗi sai → thẻ | Làm trong bản đầu |
| M4 | AI: sinh thẻ, sinh câu hỏi, giải thích, chấm bài | Làm trong bản đầu |
| M5 | Deploy GitHub Actions, backup HF dataset | Làm trong bản đầu |
| Sau | Luyện nghe/nói (Whisper trên Workers AI), tối ưu tham số FSRS từ review_log, PWA offline, nhắc học qua email/Telegram | Chưa làm |
