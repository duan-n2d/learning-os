# Curriculum — Data Engineering

Trạng thái: đã review/sửa core local B1–B5 và53 bài đồng bộ; audit trùng ý câu hỏi còn3cặp chờ quyết định ID (question-review-decisions.md), chưa gọi toàn bộ yêu cầu không trùng là hoàn tất. Người dùng đã yêu cầu review rồi sửa theo từng bậc, sau data-eng mới đến en → fr → zh → de và các track chuyên môn.

## Năm bậc và điều kiện vào

| Bậc | Bạn có thể… | Điều kiện vào | Chapter/lesson | Giờ học / thực hành | Trạng thái |
|---|---|---|---|---|---|
| 1 · Nền tảng | Từ checkout sạch chạy batch; phân loại 12 dòng; replay không thêm đơn; đối soát 17000; chứng minh rollback | Python cơ bản: hàm, dict, vòng lặp, ngoại lệ; có Python 3.11+ và Git | 2 / 11, mỗi lesson 25 phút | 4 giờ 35 / khoảng 6 giờ | Đã sửa và kiểm chứng |
| 2 · Modeling và storage | Thiết kế grain; join SCD2 nửa mở; đối soát fact; phân biệt file/table format | Qua B1, giữ 5 order làm input | 2 / 9 | 3 giờ 45 / khoảng 8 giờ | Đã sửa và kiểm chứng |
| 3 · Ingestion và orchestration | Nạp incremental; replay CDC; test chất lượng; xử lý retry/backfill | Qua B2, giữ mart và contract | 2 / 9 | 3 giờ 45 / khoảng 10 giờ | Đã sửa và kiểm chứng core local |
| 4 · Streaming, hiệu năng và governance | Giải thích state/watermark; đo plan; áp quyền/PII; ghi runbook sự cố | Qua B3, pipeline chạy lại được | 2 / 10 | 4 giờ 10 / khoảng 10 giờ | Đã sửa và kiểm chứng core local |
| 5 · Serving, AI và portfolio | Phục vụ metric; giới hạn text-to-SQL/RAG; đánh giá và quan sát chính pipeline trước | Qua B4, có contract/quyền/baseline | 1 / 8 | 3 giờ 20 / khoảng 12 giờ | Core local đã kiểm; chưa đo LLM thật |

Giờ học là focus session theo path; giờ thực hành thêm ở ngoài, chưa đo bằng người học thật. Tổng47 lesson, 19 giờ 35 học + 46 giờ thực hành. Domain và trọng số thi thử hiện có được giữ; đây không phải chứng chỉ.

## Ánh xạ 53 library cũ

Bậc là điểm đọc chính; bài cẩm nang có thể được đọc lại ở bậc sau. Ánh xạ không đồng nghĩa review đã xong.

| Slug | Bậc chính | Review từng bài |
|---|---:|---|
| access-control-rbac-rls-cls | 4 | Đã đọc; xem lecture-review.md |
| ai-agents-for-data-work | 5 | Đã đọc; xem lecture-review.md |
| analytics-approaches | 5 | Đã đọc; xem lecture-review.md |
| analytics-serving-and-bi | 5 | Đã đọc; xem lecture-review.md |
| api-and-event-ingestion | 3 | Đã đọc; xem lecture-review.md |
| bi-tools-and-self-service | 5 | Đã đọc; xem lecture-review.md |
| cdc-with-debezium | 3 | Đã đọc; xem lecture-review.md |
| cloud-storage-and-access | 4 | Đã đọc; xem lecture-review.md |
| containers-and-kubernetes-for-data | 4 | Đã đọc; xem lecture-review.md |
| data-engineering-reading-map | 1 | Đã đọc; xem lecture-review.md |
| data-modeling | 2 | Đã đọc; xem lecture-review.md |
| data-pipelines | 1 | Đã đọc; xem lecture-review.md |
| data-quality-contracts | 4 | Đã đọc; xem lecture-review.md |
| data-quality-tooling-and-observability | 4 | Đã đọc; xem lecture-review.md |
| dataops-ci-cd-and-iac | 4 | Đã đọc; xem lecture-review.md |
| encryption-and-key-management | 4 | Đã đọc; xem lecture-review.md |
| evaluation-and-observability | 5 | Đã đọc; xem lecture-review.md |
| event-streaming-platforms | 4 | Đã đọc; xem lecture-review.md |
| foundations | 1 | Đã đọc; xem lecture-review.md |
| governance-and-data-products | 4 | Đã đọc; xem lecture-review.md |
| headless-bi-and-semantic-layers | 5 | Đã đọc; xem lecture-review.md |
| infrastructure | 2 | Đã đọc; xem lecture-review.md |
| ingestion-cdc-and-streaming | 3 | Đã đọc; xem lecture-review.md |
| lifecycle-and-practice | 3 | Đã đọc; xem lecture-review.md |
| managed-and-open-ingestion-tools | 3 | Đã đọc; xem lecture-review.md |
| metadata-catalogs-and-lineage | 4 | Đã đọc; xem lecture-review.md |
| orchestration | 3 | Đã đọc; xem lecture-review.md |
| orchestrators-compared | 3 | Đã đọc; xem lecture-review.md |
| phase-1-core-foundation | 1 | Đã đọc; xem lecture-review.md |
| phase-2-modern-analytics-ai | 5 | Đã đọc; xem lecture-review.md |
| phase-3-ai-native-workflows | 5 | Đã đọc; xem lecture-review.md |
| platform-architecture-and-lifecycle | 1 | Đã đọc; xem lecture-review.md |
| privacy-and-pii-protection | 4 | Đã đọc; xem lecture-review.md |
| professional-development | 5 | Đã đọc; xem lecture-review.md |
| project-1-analytics-warehouse | 3 | Đã đọc; xem lecture-review.md |
| project-2-text2sql-chatbot | 5 | Đã đọc; xem lecture-review.md |
| project-3-rag-internal-docs | 5 | Đã đọc; xem lecture-review.md |
| project-4-llm-extraction-pipeline | 5 | Đã đọc; xem lecture-review.md |
| project-5-ai-data-platform | 5 | Đã đọc; xem lecture-review.md |
| query-engines-and-performance | 4 | Đã đọc; xem lecture-review.md |
| query-optimization | 1 | Đã đọc; xem lecture-review.md |
| rag-pipeline | 5 | Đã đọc; xem lecture-review.md |
| reverse-etl-and-activation | 5 | Đã đọc; xem lecture-review.md |
| security-posture-and-threat-modeling | 4 | Đã đọc; xem lecture-review.md |
| semantic-layer | 5 | Đã đọc; xem lecture-review.md |
| specialized-technologies | 2 | Đã đọc; xem lecture-review.md |
| storage-warehousing-and-formats | 2 | Đã đọc; xem lecture-review.md |
| stream-processing-flink | 4 | Đã đọc; xem lecture-review.md |
| streaming-architectures-and-recovery | 4 | Đã đọc; xem lecture-review.md |
| text-to-sql | 5 | Đã đọc; xem lecture-review.md |
| tong-quan | 1 | Đã đọc; xem lecture-review.md |
| transformation-and-processing | 3 | Đã đọc; xem lecture-review.md |
| window-functions | 1 | Đã đọc; xem lecture-review.md |

## Tài nguyên B1 và mốc

- Library mới: b1-workspace-and-contracts; b1-ingestion-and-transactions; b1-sql-grain-and-null; b1-window-and-query-plan-lab.
- Learn mới: b1-commit-boundary, b1-join-fanout.
- Deck mới: de-foundation-tools, 25 thẻ. de-python-ai và de-sql-spark vẫn chứa nội dung nhiều bậc; chỉ ôn thẻ đã học, không coi cả deck là điều kiện vào B1.
- Domain processing thêm 20 câu (14/6/0), sql thêm 30 (21/9/0). Các form chính xác nằm trong assessment-map.md vì app chưa tự lọc bậc.
- foundations-checkpoint: 10 câu/12 phút, ≥7/10; sql-checkpoint: 10 câu/15 phút, ≥7/10; b1-project: 20 câu/25 phút, ≥14/20 và mọi tiêu chí thực hành đều đạt.

## Bản đồ 17 path lesson cũ

| Lesson cũ | Bậc đích |
|---|---:|
| dimensional-basics | 2 |
| scd | 2 |
| cdc | 3 |
| window-functions | 1 |
| null-subquery | 1 |
| parquet | 2 |
| avro-orc | 2 |
| delta-lake | 2 |
| iceberg | 2 |
| spark-shuffle | 4 |
| spark-tuning | 4 |
| streaming-watermark | 4 |
| exactly-once | 4 |
| airflow-dags | 3 |
| airflow-practices | 3 |
| dbt-incremental | 3 |
| dbt-snapshots-tests | 3 |

`cdc` đã chuyển từ modeling sang chapter ingestion B3 với ID giữ nguyên. Năm learn cũ thuộc B2 (star-schema-grain/scd-type-2/medallion-lakehouse), B3 (cdc-log-based) và B4 (data-quality-contracts); Ba learn B2 đã review/render trong lô B2; cdc-log-based đã sửa/render ở B3; data-quality-contracts còn chờ B4.

Các deck hiện có được giữ ID: core B2–B4; sql-spark B1/B3/B4; python-ai B1/B5; cdc-streaming B3/B4; quality-orchestration B3/B4; query-engines-sql B1/B4; platform-devops B4; metadata-governance B4; security-privacy B4; bi-reverse-etl B5. Không chuyển thẻ sang deck khác để tránh đổi ID.

Mọi9chapter hiện kết bằng <chapter>-checkpoint. Ở chapter chốt bậc, project vàgate bậc nằm ngay trước checkpoint cuối; checkpoint chốt checklist và kết quả, không bỏ dự án. Các ví dụ SaaS/cloud/LLM thật chưa chạy được ghi rõ trong bài/lab, không suy từ fixture thành cam kết production.


Cập nhật quyết định ID: người dùng đã duyệt thay một câu mỗi cặp; ba cặp được xử lý trong nguồn, giữ câu còn lại, ghi old→new ở question-review-decisions.md. Báo cáo ID hiện hành: practice/runtime-evidence/approved-question-id-check.json. Chưa seed/deploy. Các ghi chú “chờ quyết định” phía trên là trạng thái lịch sử, không còn là blocker.
