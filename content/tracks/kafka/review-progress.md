## 2026-12-07 — thêm sáu checkpoint và bank theo domain

Đã triển khai blueprint tại `blueprint-track-points.md`: 6 chặng, giờ học và giờ thực hành tách riêng; 395 phút học và 960 phút thực hành dự kiến. Path giữ 11 ID bài cũ, thêm đúng 6 bài `<chapter>-checkpoint`, mỗi bài có 6 dòng “Tôi làm được”, project nối artifacts của chặng trước, input/output, tiêu chí đo được, checklist tự chấm/gợi ý ôn; domain test 10 câu/10 phút, đạt 8/10.

Thêm 60 câu trong sáu bank `fundamentals`, `ingestion`, `contracts`, `processing`, `reliability`, `operations`; mỗi bank 10 câu, độ khó 4/4/2, có single/multi và đáp án single phân bố cả bốn vị trí. Giữ nguyên cả 12 ID câu nguồn; tổng hiện tại 72 câu. [Review trùng ngữ nghĩa](question-semantic-review-2026-12-07.md) ghi các điểm gần nhau nhưng kiểm quyết định khác nhau. Không có stem trùng chuẩn hóa.

`check_domain_filters.mjs` gọi hàm `createExam` hiện hành với toàn bộ YAML và in-memory adapter: 6/6 domain trả 10 câu đúng domain; bank/checkpoint/difficulty/answer-position hợp lệ; 0 thay đổi D1 thật. Đây chưa phải browser/live-D1. `npm run validate`, `npm run content:check`, Avro 1.12.1 đạt; broker KRaft 4.1.2 đã chạy ở lô trước, lab code không đổi. Không seed/deploy.

Còn technical/factual review đầy đủ từng step/library/path, render/browser check tương tác path/checkpoint, thực hành Kafka Connect/Debezium/Registry/Flink/object store đầu-cuối và kiểm nghiệm managed service. Full track vẫn incomplete.

## 2026-12-07 — áp dụng tám sửa explanation không đổi ID

Đã sửa Q1, Q2, Q4–Q9 trong `questions/foundations.yaml` theo review kỹ thuật: key/partitioner và giới hạn ordering; assignment không suy ra app-worker concurrency; compaction/tombstone/retention; điều kiện Debezium PostgreSQL; reader default trong Avro; watermark không chứng nhận event đầy đủ; lag và commit theo partition; DLQ có PII/secret/retention và replay boundary. Chỉ field `explanation` đổi. Receipt so với snapshot ban đầu: 12/12 IDs giữ nguyên, 0 field khác đổi. `npm run validate` và `npm run content:check` đạt. Avro 1.12.1 chạy lại đạt; broker KRaft receipt hiện có đã kiểm thực tế trước lần sửa explanation, không có lab-code change trong lô này. Không seed/deploy.

Blueprint/taxonomy sáu chặng, path checkpoints/mini-projects, domain bank, semantic duplicate audit, end-to-end CDC và các giới hạn runtime khác vẫn chưa hoàn tất; full_track_review_complete=false.

# Tiến độ review Kafka cho Data Engineer

## 2026-12-04 — đọc toàn bộ nguồn và kiểm broker/Avro thật

Đã đọc đủ **2 learn/10 step/3 check, 2 library, 25 thẻ, 12 câu và 11 guide path**. [Nhận xét từng bài/thẻ, giới hạn và phần thiếu](technical-review-findings.md). Có [tám đề sửa explanation](question-review-decisions.md), giữ stem/options/answer/difficulty/ID; chưa áp dụng sửa kiến thức hoặc taxonomy.

Broker KRaft Kafka 4.1.2 thật kiểm 24 record và ordering theo key, group ba members chia hai partition (1/1/0), child exit 23 sau ghi sink trước commit làm replay offset 0. Sink append 2 dòng, unique sink 1; committed-next là 1. Lịch xử lý offset 1 trước 0 rồi commit 2 xác nhận gap bị bỏ khi restart. Avro 1.12.1 kiểm reader default, forward đọc bỏ field, required field/type mismatch và writer không được bỏ field dù có default. Binary/venv ở cache riêng, không đổi dependency app.

`validate` và `content:check` exit 0; đối chiếu toàn bộ nguồn với mốc kiểm kê và sửa hiển thị đã phát hành: **0 sửa kiến thức mới, 0 đổi ID**. Broker/client/SQLite đã đóng, fixture được dọn. Chưa kiểm HA, compaction, transaction/read_committed, Connect/Debezium/Registry hoặc pipeline Parquet đầu-cuối. Sáu domain path vẫn lệch domain bank; blueprint/checkpoint/mini-project và sửa nội dung còn chờ. **Chưa nghiệm thu toàn track**, không seed/deploy lô này; bản sửa hiển thị đã phát hành riêng ở `da24ea8`.

## 2026-12-04 — render và sửa trình bày

Đã kiểm toàn bộ learn/library hiện có và sửa các lỗi trình bày đo được. Đạt 30 trạng thái sơ đồ, 2 kiểm motion và 6 lượt library. Giữ nguyên ID; validate/content:check đạt. [Phạm vi và bằng chứng](render-review.md).

Chưa review hoàn tất kiến thức/thực hành hoặc nghiệm thu bậc. Blueprint vẫn chờ duyệt; không seed/deploy.

## Mốc kiểm kê ban đầu

Đã hoàn tất kiểm kê nguồn Bước 0 ngày 2026-12-04. Có 25 thẻ, 12 câu, 2 library và 2 learn. Xem [kiểm kê đầy đủ và khoảng thiếu](inventory-review.md).

Chưa sửa nội dung/ID, chưa review theo bậc hoặc nghiệm thu toàn track. Chờ duyệt kiểm kê trước khi lập blueprint/track point theo goal-objective.md. Không seed/deploy.
