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
