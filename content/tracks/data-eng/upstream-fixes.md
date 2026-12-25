# Các sửa đổi cần chuyển về learning-data-platform

Ngày review: 2026-12-03. Người dùng đã cho phép sửa trực tiếp bài đồng bộ và yêu
cầu ghi rõ thay đổi cần đưa về repo gốc. Chưa có commit, push hoặc sửa repository
gốc. Chạy `scripts/sync-knowledge.mjs` trước khi chuyển các bản sửa này về nguồn
có thể ghi đè chúng.

| Bản trong app | Bài nguồn | Thay đổi cần chuyển | Phân loại |
|---|---|---|---|
| `library/query-optimization.md` | `content/vi/skills/sql/query-optimization.md` | Bỏ khẳng định index chỉ hữu ích khi lọc phần lớn dòng; bổ sung covering index/thứ tự. Sửa khẳng định COUNT/aggregate luôn phải chạm payload mọi dòng; nêu tối ưu tùy engine. Bitmap index không có ở mọi engine. | Đính chính sự thật và phạm vi áp dụng |
| `library/data-pipelines.md` | `content/vi/skills/python/data-pipelines.md` | Ghi validator mẫu chỉ là phác thảo hai quy tắc, giả định amount đã có kiểu số; chưa kiểm null/ngày/giá trị không hữu hạn/định danh. Thêm đường tới lab có ca lỗi. | Bổ sung giới hạn, tránh dùng mẫu như validator hoàn chỉnh |
| `library/window-functions.md` | `content/vi/skills/sql/window-functions.md` | Thêm fixture cùng timestamp, kết quả RANGE/ROWS và phân biệt thứ tự kỹ thuật với sequence nghiệp vụ. | Bổ sung ví dụ thực thi; không đổi semantics cũ |
| `library/phase-1-core-foundation.md` | `content/vi/roadmap/phase-1-core-foundation.md` | Bỏ dự đoán tuyệt đối AI không thể thay thế; nêu trách nhiệm tự kiểm của người học. Thêm đường vào bậc nền tảng, phân biệt bậc 1 với toàn giai đoạn 8 tuần. | Chỉnh cách diễn đạt và trình tự học |

Bốn bài `b1-*.md` mới và lab nằm riêng trong learning-os, không có marker synced.
Khi đưa link mới về website nguồn, phải tạo đích tương ứng hoặc đổi sang liên kết
phù hợp; không sao nguyên đường `/library/data-eng/...` rồi giả định website gốc
có cùng router. `source_repo` trong các bài gốc giữ nguyên nguồn xuất xứ.

Sau B1–B3 còn 34 bài đồng bộ chưa review sâu. Không coi file này là xác nhận
53 bài đã đạt chất lượng. Mỗi lô sau sẽ bổ sung các sửa đổi cụ thể vào bảng.

## Bổ sung từ lô B2

| Bản trong app | Bài nguồn | Sửa cần chuyển | Phân loại |
|---|---|---|---|
| library/data-modeling.md | content/vi/skills/data-engineering/data-modeling.md | Attributes trong Anchor Modeling có thể static hoặc historized; không phải mọi attribute đều có lịch sử. Thêm nguồn gốc thuật ngữ và lab grain/SCD2. | Đính chính thuật ngữ và bổ sung kiểm chứng |
| library/specialized-technologies.md | content/vi/skills/field-guide/specialized-technologies.md | Bỏ mặc định retention bảy ngày chung Delta/Iceberg; phân biệt log/metadata/file/expire. Sửa tab trong YAML contract thành space để parse được. Temporal join xử lý valid_to NULL. | Đính chính sự thật, sửa cú pháp và lỗi lọc bản hiện tại |

Hai bài mới b2-modeling-and-scd2-lab và b2-storage-snapshots-lab nằm riêng, chưa có
trang tương ứng ở repo nguồn. Ba learn cũ và 11 back trong de-core-concepts cũng
được sửa trong app; chúng không có source_repo của bài library nên không được
hiểu là đã tự đồng bộ về repository gốc.

## Bổ sung từ lô B3

| Bài nguồn | Sửa cần chuyển |
|---|---|
| content/vi/skills/data-engineering/api-and-event-ingestion.md | Cursor không tự snapshot isolation; helper retry hỗ trợ HTTP-date/giới hạn/đóng response; webhook ký timestamp+body, signed ID/dedup/conflict; fold không im lặng bỏ event lạ. Chuyển cả test/protocol tương ứng hoặc dẫn lab, không chỉ thay code không có kiểm chứng. |
| content/vi/skills/data-engineering/cdc-with-debezium.md | Sửa MERGE stale delete/resurrect bằng tombstone và version; LSN cần thứ tự đủ phân xử; rõ ranh giới capture/sink; replication/quorum có fault model. |
| content/vi/skills/data-engineering/ingestion-cdc-and-streaming.md | Full scan đòi complete scope; không suy hard delete từ extract thiếu. |
| content/vi/skills/data-engineering/managed-and-open-ingestion-tools.md | License theo thành phần Airbyte, MAR distinct key/plan; destination merge không mặc định tương đương. |
| content/vi/skills/data-engineering/orchestrators-compared.md | Bỏ superlative/ngưỡng chuyển tool không có cơ sở; timezone rõ; không dedup arbitrary bằng drop_duplicates; phân biệt stub với runnable task. |
| content/vi/projects/project-1-analytics-warehouse.md | Raw theo minimization, access và retention; không giữ PII/secret vô hạn. |

B3 còn sửa learn CDC và8 back trong app, không tự push về nguồn. Lab trigger không
được thay nhãn thành Debezium đã kiểm; source MERGE được chạy bằng DuckDB, không
là bằng chứng Kafka Connect/Iceberg sink hoặc dịch vụ managed đã triển khai.


## Bổ sung từ lô B4

Người dùng cho phép sửa trực tiếp bài đồng bộ; chưa push về repository nguồn.
Chi tiết từng lỗi/phạm vi kiểm ở lecture-review.md (mục B4). Chuyển các diff sau:

| Source repo path | Sửa cần chuyển |
|---|---|
| `content/vi/skills/data-engineering/access-control-rbac-rls-cls.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng access-control-rbac-rls-cls của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/containers-and-kubernetes-for-data.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng containers-and-kubernetes-for-data của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/data-quality-contracts.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng data-quality-contracts của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/data-quality-tooling-and-observability.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng data-quality-tooling-and-observability của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/dataops-ci-cd-and-iac.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng dataops-ci-cd-and-iac của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/encryption-and-key-management.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng encryption-and-key-management của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/event-streaming-platforms.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng event-streaming-platforms của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/governance-and-data-products.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng governance-and-data-products của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/metadata-catalogs-and-lineage.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng metadata-catalogs-and-lineage của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/privacy-and-pii-protection.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng privacy-and-pii-protection của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/security-posture-and-threat-modeling.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng security-posture-and-threat-modeling của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/stream-processing-flink.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng stream-processing-flink của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |
| `content/vi/skills/data-engineering/streaming-architectures-and-recovery.md` | Chuyển sửa đúng sự thật/phạm vi và ví dụ đã kiểm nêu ở hàng streaming-architectures-and-recovery của review B4; giữ nguồn và đổi liên kết lab phù hợp router repo gốc. |

Hai bài b4-*-lab và runner/evidence là nội dung bổ sung trong app; nếu đưa về nguồn phải chuyển cùng fixture/dependencies và phạm vi local. Không chỉ copy log xanh rồi tuyên bố cloud/broker đã kiểm. Sửa back/learn/bank trong app không tự đồng bộ về library gốc.


## Bổ sung từ lô B5 và hai bài bản đồ

| Source repo path | Sửa cần chuyển |
|---|---|
| `content/vi/skills/data-engineering/bi-tools-and-self-service.md` | Tableau user filter khác UI-only filter; Power BI workspace role bypass; Superset/Jinja/firewall boundaries; local lab không là BI SaaS test. |
| `content/vi/skills/data-engineering/headless-bi-and-semantic-layers.md` | LookML khai báo payment_status trước filter; validated server context và cache scope/version; bỏ safest tuyệt đối, đánh dấu MetricFlow/Looker chưa compile. |
| `content/vi/skills/data-engineering/reverse-etl-and-activation.md` | NULL payment history; composable còn copies; MD5 email không stable person ID, kiểm verified/fanout/merge; trigger POST retry cần idempotency; bỏ tin sở hữu/gói dễ cũ. |
| `content/vi/index.md` | Phân biệt roadmap nguồn24tuần với curriculum app; bỏ mô tả runtime static nguồn thành kiến trúc app. |
| `content/vi/skills/references/data-engineering-reading-map.md` | Gộp URLtableformat trùng, phân biệt note bên ngoài với spec chính thức, giữ attribution/không copy notes. |
| `content/vi/skills/ai/semantic-layer.md` | Bổ sung liên kết B5 lab với scope typed-request/lexical thật; giữ phần generation/vector/SaaS như mở rộng chưa kiểm, không chuyển log local thành model accuracy. |
| `content/vi/skills/ai/text-to-sql.md` | Bổ sung liên kết B5 lab với scope typed-request/lexical thật; giữ phần generation/vector/SaaS như mở rộng chưa kiểm, không chuyển log local thành model accuracy. |
| `content/vi/projects/project-2-text2sql-chatbot.md` | Bổ sung liên kết B5 lab với scope typed-request/lexical thật; giữ phần generation/vector/SaaS như mở rộng chưa kiểm, không chuyển log local thành model accuracy. |
| `content/vi/skills/data-engineering/analytics-serving-and-bi.md` | Bổ sung liên kết B5 lab với scope typed-request/lexical thật; giữ phần generation/vector/SaaS như mở rộng chưa kiểm, không chuyển log local thành model accuracy. |
| `content/vi/projects/project-3-rag-internal-docs.md` | Bổ sung liên kết B5 lab với scope typed-request/lexical thật; giữ phần generation/vector/SaaS như mở rộng chưa kiểm, không chuyển log local thành model accuracy. |
| `content/vi/skills/ai/rag-pipeline.md` | Bổ sung liên kết B5 lab với scope typed-request/lexical thật; giữ phần generation/vector/SaaS như mở rộng chưa kiểm, không chuyển log local thành model accuracy. |
| `content/vi/skills/ai/evaluation-and-observability.md` | Bổ sung liên kết B5 lab với scope typed-request/lexical thật; giữ phần generation/vector/SaaS như mở rộng chưa kiểm, không chuyển log local thành model accuracy. |
| `content/vi/projects/project-5-ai-data-platform.md` | Bổ sung liên kết B5 lab với scope typed-request/lexical thật; giữ phần generation/vector/SaaS như mở rộng chưa kiểm, không chuyển log local thành model accuracy. |

Hai bài B5 mới và service/evaluator/report là bổ sung local; chuyển cùng fixture và giới hạn nếu đưa về nguồn, đổi link/router cho đúng. 10back trong app giữfront/ID, không tự push về library nguồn. Toàn53bài đã đọc, nhưng không ghi mọi bài đều đã sửa hoặc mọi ví dụ đã triển khai.

## Mobile article presentation corrections identified by render

Transfer to `content/vi/skills/data-engineering/cdc-with-debezium.md`: insert an HTML `<wbr>` line-break opportunity inside the long inline Java class name `io.debezium.transforms.ExtractNewRecordState`. This is a presentation-only fix; DOM text/copy value remains the exact class name. Validate at 390px viewport before syncing.

Transfer to `content/vi/skills/data-engineering/streaming-architectures-and-recovery.md`: add `<wbr>` break opportunities between segments of the long Kafka Connect setting `errors.deadletterqueue.context.headers.enable`. This preserves the exact setting text/copy value while allowing mobile wrapping.

## 2026-12-06 — remove repeated B5 boilerplate from synced library articles

Rewrote the identical B5 status paragraph into article-specific bridge notes so each article now points to the relevant lab and states its own verification boundary. Transfer these changes to the listed source files in `learning-data-platform`:

| Source repo path | Change to transfer |
|---|---|
| `content/vi/skills/data-engineering/analytics-serving-and-bi.md` | Replace shared B5 paragraph with metric-serving fixture scope; no BI SaaS/NL query claim. |
| `content/vi/skills/ai/evaluation-and-observability.md` | Replace with article-specific eval/trace/cost scope and no provider call. |
| `content/vi/projects/project-2-text2sql-chatbot.md` | Explain typed metric/authorization precheck; natural-language generation remains separate. |
| `content/vi/projects/project-3-rag-internal-docs.md` | Explain ACL/evidence relation; no vector retrieval/generation claim. |
| `content/vi/projects/project-5-ai-data-platform.md` | State capstone integration and local-only B5 boundary. |
| `content/vi/skills/ai/rag-pipeline.md` | Point from retrieval baseline to local eval/trace lab without claiming embedding/generation. |
| `content/vi/skills/ai/semantic-layer.md` | Point to typed metric/authorization fixture, not a deployed BI semantic engine. |
| `content/vi/skills/ai/text-to-sql.md` | Point to schema/metric authorization checks; NL-to-SQL generation remains outside current fixture. |

No source repository has been changed or pushed by this task.


## 2026-12-06 ? specialize lifecycle article on incident handoff

Transfer to `content/vi/skills/data-engineering/lifecycle-and-practice.md`: replace the generic Data Engineer versus Software Engineer and portfolio sections (already covered by `professional-development.md`) with a concrete late-source incident runbook example and a handoff exercise. The new section uses freshness, lag, errors, commit timing, safe replay, reconciliation, ownership, and closure criteria; preserve the source article's lifecycle focus.
