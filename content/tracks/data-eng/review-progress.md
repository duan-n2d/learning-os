# Tiến độ review thực thi — Data Engineering

## Trạng thái

**Part 1 hoàn tất source-only.** Review B1–B5, 53/53 bài library đồng bộ, 65 bài library hiện có, 377 thẻ, 280 câu, 47 lesson path và 8 bài learn. Không seed/deploy; không ghi D1.

## Bằng chứng hiện hành

- Question semantic scan đã so sánh đủ 280 câu; 11 cặp candidate được xem thủ công: 3 cặp trùng mục tiêu đã thay một câu mỗi cặp, 8 cặp còn lại có mục tiêu/đáp án khác nhau. Sáu lần thay ID tổng cộng (ba trước đó và ba mới) đều có old→new trong `practice/runtime-evidence/approved-question-migrations.json`; 118 ID câu gốc giữ nguyên, không có ID mất ngoài manifest. Xem `question-review-decisions.md` và `practice/runtime-evidence/revision-results.json`.
- Library scan: 65 bài, 5 cặp vượt ngưỡng TF-IDF được review thủ công; không có đoạn chuẩn hóa nào từ 160 ký tự bị lặp; scope giữ lại được giải thích ở `library-similarity-review.md`. Một overlap thật giữa lifecycle và professional-development đã được thay bằng tình huống sự cố nguồn trễ và runbook bàn giao.
- B1–B3: 28 unit tests đạt. B5: 24/24 fixture, 7 engine denial, giới hạn công việc/số dòng, cache theo người dùng và thu hồi quyền, HTTP loopback, trace redaction đều đạt; không gọi provider.
- 8 learn diagrams/118 trạng thái đã render đạt. 65 library articles × desktop/mobile/dark = 195 trạng thái render đạt; không lỗi trang, tràn ngang hay API write.
- `node scripts/seed.mjs --check` và `node scripts/content-report.mjs --check` đạt: 10 track, 116 deck, 3.891 cards, 2.021 questions, 394 lesson, 342 articles, 137 step lesson, 35 concept; 0 exact duplicate article groups.
- Link audit gần nhất: 115/116 URL trả HTTP 200; EUR-Lex trả HTTP 202 và được giữ nguyên, không coi là lỗi nội dung. Không tuyên bố đã chạy cloud/SaaS/broker/LLM thật nếu fixture không gọi chúng.

## Các thay đổi cần chuyển về upstream

`upstream-fixes.md` ghi đường dẫn và nội dung cần chuyển cho repo `learning-data-platform`, gồm các sửa mobile `<wbr>`, loại boilerplate B5 lặp, và tách mục tiêu lifecycle/runbook khỏi career/portfolio. Repo nguồn chưa bị sửa.

## Tiếp theo

Theo thứ tự đã duyệt: `en → fr → zh → de → databricks-de → dp600 → kafka → sysdesign → ai-eng`, rồi cross-track audit và final audit. Không seed/deploy.
