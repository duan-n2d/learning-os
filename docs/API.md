# API — learning-os

Mọi endpoint nằm dưới `/api`, nhận/trả JSON. Kiểu dữ liệu trong [`shared/types.ts`](../shared/types.ts).
Trừ `/api/health`, mọi request cần header `Authorization: Bearer <APP_TOKEN>`. Sai token → `401 {error}`.
Lỗi luôn có dạng `{ "error": "<câu tiếng Việt nói rõ chuyện gì và cách sửa>" }` với status 4xx/5xx.

## Hôm nay
| Method | Path | Trả về |
|---|---|---|
| GET | `/today` | `Today`: kế hoạch tối nay do app tự xếp (`plan`: review → lesson → test), tổng phút, ghi chú còn dở, phiên đang mở, hạn thi gần nhất, tổng tuần |
| GET | `/auth/check` | `{ok:true}` để kiểm tra token |

## Ôn tập (flashcard, FSRS)
| GET | `/review/queue?track=&deck=&limit=&extra_new=` | `{cards: ReviewCard[], due_total, new_left}`. `ReviewCard.preview[1..4]` = thời điểm (ms) gặp lại nếu chấm mức đó |
|---|---|---|
| POST | `/review/:cardId` `{rating: 1..4, duration_ms}` | `{due, state, preview}`. Nếu `due` < bây giờ + 20 phút, client đưa thẻ lại cuối hàng trong phiên |
| POST | `/cards/:id/reset` | Thẻ thành thẻ mới |

Mức 1..4 = Quên mất / Nhớ lờ mờ / Nhớ ra / Thuộc rồi.

## Lộ trình
| GET | `/tracks` | `TrackSummary[]` (số thẻ, đến hạn, thẻ mới, số câu hỏi) |
|---|---|---|
| GET | `/tracks/:id` | `TrackDetail`: bộ thẻ, domain (số câu, lượt làm, số đúng), 10 bài test gần nhất |
| GET | `/tracks/:id/path` | `TrackPath`: chương → bài (trạng thái, số ghi chú), `current_lesson_id` (dấu trang) |
| GET | `/lessons/:id` | `Lesson` + `chapter_title`, `chapter_position` |
| PUT | `/lessons/:id/progress` `{status: todo|learning|mastered}` | |
| POST/PUT/DELETE | `/tracks`, `/tracks/:id` | Tạo/sửa/xoá track (`exam` = blueprint) |

## Phiên học tập trung
| POST | `/focus` `{lesson_id?, track_id?, minutes?}` | `FocusSession` (mặc định `settings.session_minutes`). Đóng phiên đang mở nếu có. Bài `todo` → `learning` |
|---|---|---|
| GET | `/focus/:id` | `FocusSession` kèm `lesson`, `note` (ghi nhanh của phiên), `server_now` để đồng bộ đồng hồ |
| POST | `/focus/:id/extend` `{minutes: 10}` | Học thêm |
| POST | `/focus/:id/end` `{mastered?: boolean}` | Kết thúc (tự tính `ended_early`); `mastered` đánh dấu bài đã nắm |

Hết giờ = `started_at + (planned_min + extra_min) * 60000`.

## Ghi chú
| GET | `/notes?track=&lesson=&q=` | `Note[]` mới sửa trước |
|---|---|---|
| GET | `/notes/:id` | `Note` |
| POST | `/notes` `{track_id?, lesson_id?, session_id?, kind: quick|long, title, body}` | `Note` |
| PUT | `/notes/:id` `{title?, body?, kind?, lesson_id?, track_id?}` | `Note` (autosave: debounce phía client) |
| DELETE | `/notes/:id` | |

## Nhìn lại tuần
| GET | `/week?start=YYYY-MM-DD` | `Week`: lưới track × 7 ngày (phút), tổng tuần, câu trả lời phản tư, `prev`/`next` |
|---|---|---|
| PUT | `/week/:monday` `{answers: {fast, stuck, next}}` | |

## Bài test / thi
| POST | `/exams` `{track_id, mode: short|long, count?, domain?}` | `{id}` |
|---|---|---|
| GET | `/exams/:id` | `Exam`. Đáp án chỉ có khi đã nộp (hoặc test ngắn: câu đã chấm). `deadline`, `server_now` cho đồng hồ |
| POST | `/exams/:id/check/:qid` `{response}` | Test ngắn: `CheckResult` chấm ngay |
| PUT | `/exams/:id/answers/:qid` `{response?, flagged?}` | Thi dài: lưu câu trả lời / đánh dấu xem lại |
| POST | `/exams/:id/submit` | `Exam` đã chấm, `result` (pct, passed, domains, mistakes_added) |
| POST | `/exams/:id/regrade/:qid` | Chấm lại bài viết |
| GET | `/exams?track=` | `ExamSummary[]` |

`response`: single = số; multi = mảng số; text/essay = chuỗi.

## Thẻ, câu hỏi, mục tiêu, AI, cài đặt
| GET/POST/PUT/DELETE | `/decks`, `/decks/:id`, `/cards`, `/cards/:id` | Quản lý thẻ (`han_viet` cho thẻ tiếng Trung) |
|---|---|---|
| GET | `/tracks/:id/questions?domain=` | `BankQuestion[]` |
| POST/DELETE | `/questions`, `/questions/:id` | |
| GET/POST/DELETE | `/goals`, `/goals/:id` `{track_id, title, target_date}` | `Goal[]` (có `days_left`) |
| POST | `/ai/cards` `{deck_id, topic, notes, count}` | AI soạn thẻ (có thể dùng ghi chú làm `notes`) |
| POST | `/ai/questions` `{track_id, domain, count, difficulty, topic}` | AI soạn câu hỏi |
| POST | `/ai/explain` `{card_id | question_id + user_answer | context, question?}` | `{text}` markdown |
| GET | `/ai/status` | `AiStatus`: nhà cung cấp theo thứ tự thử, model, nguồn key, 4 ký tự cuối của key |
| PUT | `/ai/providers/:id` `{api_key?, model?, clear_key?}` | Lưu key (mã hoá AES-GCM trong D1, không bao giờ trả ra) / model |
| POST | `/ai/providers/:id/test` | `AiTestResult`: gọi thử một câu ngắn |
| PUT | `/ai/order` `{order: string[]}` | Thứ tự thử nhà cung cấp |
| GET/PUT | `/settings` | `Settings` (`new_per_day`, `session_minutes`, `theme`, `desired_retention`) |
| GET/POST | `/export`, `/import` | Sao lưu / khôi phục toàn bộ |
