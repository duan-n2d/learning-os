# Câu hỏi trùng ý: thay thế đã được duyệt và áp dụng

Người dùng duyệt thay một câu mỗi cặp, ghi old→new và không seed. Đã sửa file nguồn,
giữ câu đối chiếu còn lại, type và difficulty; không ghi DB hoặc lịch sử attempts.
Các stem mới được viết rõ khoảng trắng/câu chữ; bảng dưới là ID thực tính từ nội dung
cuối, thay cho ID dự kiến trong bản đề xuất trước. Không coi đây là migration DB đã chạy.

| Domain | ID cũ | ID mới | Câu giữ nguyên | Lý do |
|---|---|---|---|---|
| processing | `s_184a641070aef44e` | `s_504058715f96baa3` | `s_e673d19a1c081c2f` | Chuyển từ nhận diện tên window sang áp dụng quy tắc gap và giải thích kết quả. |
| processing | `s_f9de5e3726495bd7` | `s_9812de753995c78b` | `s_079ec267fcf51bd8` | Kiểm phạm vi idempotency trên hai thao tác và tác dụng phụ, khác câu upsert một bảng và khác bài tombstone/version đã có trong CDC. |
| storage-formats | `s_55abd31e763fd733` | `s_91a3c5bb236419f0` | `s_76a8b6009e01b130` | Kiểm partition evolution và quan hệ metadata/file, khác câu predicate pruning chỉ đổi ngày. |

## s_184a641070aef44e → s_504058715f96baa3

Cũ: Cần gộp các click thành phiên: một phiên kết thúc khi người dùng không hoạt động 30 phút. Loại cửa sổ nào phù hợp?

Mới: Ba click cùng người dùng có event_time 10:00, 10:20 và 11:05. Session gap là 30 phút, không có click khác và các event đã đến đủ. Sau khi hoàn tất việc gom phiên, có mấy session?

Giữ type single, difficulty 1.

## s_f9de5e3726495bd7 → s_9812de753995c78b

Cũ: Sink của job streaming là bảng upsert theo khoá và nguồn là at-least-once, có thể gửi trùng. Cách đơn giản nhất để có kết quả như exactly-once là gì?

Mới: Consumer nhận cùng event E7 hai lần. Mỗi lần nó upsert orders theo order_id và INSERT vào notification_outbox với một UUID mới. Bảng orders cuối cùng có một dòng. Điều này có đủ chứng minh cả hai thao tác đều idempotent không?

Giữ type single, difficulty 2.

## s_55abd31e763fd733 → s_91a3c5bb236419f0

Cũ: Bảng Iceberg dùng partition transform days(event_ts). Analyst viết WHERE event_ts >= '2025-03-01' AND event_ts < '2025-03-02'. Điều gì xảy ra?

Mới: Iceberg đổi partition spec từ days(event_ts) sang hours(event_ts). Có bắt buộc rewrite toàn bộ file cũ trước khi tiếp tục đọc bảng không?

Giữ type single, difficulty 2.

Manifest máy đọc: practice/runtime-evidence/approved-question-migrations.json.
Script kiểm chỉ cho phép mất các old ID đúng trong manifest; mọi ID thẻ/lesson/
library/learn khác phải giữ. ID câu giữ lại và ID thay thế mới đều được kiểm tồn tại.
Khi seed sau này cần xử lý bản ghi cũ/lịch sử theo quyết định riêng; đợt này chưa seed.
Exact-match 0 không chứng minh mọi nội dung tương tự đều đã được loại bỏ.

Đối chiếu toàn bank trước chốt phát hiện phương án tombstone dự kiến đã có câu ở streaming-cdc. Vì yêu cầu không trùng, bản thay thế cuối dùng phạm vi idempotency orders + notification_outbox; không tạo lại câu tombstone chỉ đổi version. Bảng trên và manifest là bản cuối.

Nguồn đối chiếu cho bản thay thế: [Flink session windows](https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/operators/windows/), [Iceberg evolution](https://iceberg.apache.org/docs/latest/evolution/), [Debezium outbox event ID](https://debezium.io/documentation/reference/transformations/outbox-event-router.html). Ví dụ outbox là phản ví dụ tự đặt về retry, không tuyên bố đã chạy Debezium.


## New similarity scan (2026-12-06)

Reviewed all 280 question stems with a character 2-4 gram TF-IDF candidate scan (11 pairs at cosine >= 0.35), then manually compared the stem, answer, choices and explanation. There are no exact normalized stem duplicates. The scan identified three additional likely semantic duplicates: WAP (`s_668b1fb659998435` / `s_0426b4c74bf92166`), inferred member (`s_bdf6082de204cdf0` / `s_1f90da1c721bc0e2`), and idempotent retry strategies (`s_9250dd1862b4a70a` / `s_ad75e59ac6098487`). Eight other candidates test distinct or complementary outcomes. Details: `practice/runtime-evidence/semantic-review-2026-12-06.json`.

At the time of the initial scan, no new question stems or IDs had been changed. The three previously approved old-to-new migrations remained separately recorded. The three further pairs and initial proposals below were pending at that point; the follow-up execution recorded after that review supersedes the pending state.

## Applied old-to-new mapping for 3 additional semantic duplicate pairs

The current bank has zero exact normalized duplicate stems. Manual review found three additional same-objective pairs. Per the user's instruction to finish the follow-up plan, one question in each pair was replaced in source, with type and difficulty preserved; the remaining question in each pair stays as the keeper. No database or learning history was changed.

- `s_0426b4c74bf92166` -> `s_7b7b7d1f439c634c`: duplicate Write-Audit-Publish prompt replaced with a dbt source-freshness/SLA scenario.
- `s_1f90da1c721bc0e2` -> `s_e0345544920cdb82`: duplicate inferred-member prompt replaced with Flink sink-backpressure diagnosis.
- `s_ad75e59ac6098487` -> `s_8882f934f3714da0`: duplicate idempotent-retry prompt replaced with the checkpoint/commit-to-snapshot freshness trade-off.

The applied stems, choices, answer keys, explanations, and ID calculations are in `practice/runtime-evidence/semantic-review-2026-12-06.json`. The replacements preserve `type` and `difficulty`; the checkpoint/freshness replacement was chosen to avoid introducing another small-file/compaction question. The migration manifest and revision receipt include all six approved replacement pairs. No seed or deploy.
