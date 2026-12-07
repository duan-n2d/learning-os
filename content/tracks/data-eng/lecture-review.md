# Review và sửa theo bậc — Data Engineering

## Phạm vi đã hoàn tất ở lô B1

Review nội dung, ví dụ, thứ tự kiến thức và kiểm thực hành; không chỉ kiểm YAML.
Đã đọc trọn sáu bài đồng bộ trong bảng dưới và bốn bài B1 mới. 47 bài đồng bộ
còn lại chưa được xác nhận review sâu ở thời điểm hoàn tất lô B1. Lộ trình toàn
track nằm trong [curriculum.md](curriculum.md); sửa cần chuyển về nguồn nằm trong
[upstream-fixes.md](upstream-fixes.md).

| Bài hiện có | Nhận xét chi tiết | Xử lý |
|---|---|---|
| foundations | Vòng đời, grain, ownership và conformed dimension được giải thích đầy đủ. Bài tổng quan không thay thế hướng dẫn code hoặc cung cấp một lab tự chạy. Chưa thấy lỗi sự thật cần sửa trong phạm vi đọc. | Giữ làm nền kiến trúc; thêm bậc B1/lab riêng, tránh viết lại cùng cẩm nang. |
| platform-architecture-and-lifecycle | Phân biệt trách nhiệm nguồn/ingestion/compute/serving và ranh giới tin cậy tốt. Bài tập thiết kế khá rộng, vượt điều kiện vào của người chưa viết pipeline. | Giữ bài; dùng như bản đồ hệ thống, bắt đầu thực thi từ batch nhỏ B1 trước. |
| phase-1-core-foundation | Có đầu ra và thứ tự 8 tuần, nhưng summary dự đoán tuyệt đối AI không thể thay thế kỹ năng. Giai đoạn 8 tuần không đồng nhất với bậc nhập môn của app. | Sửa cách diễn đạt; thêm đường vào bốn bài B1 và phân biệt thời lượng giai đoạn/bậc. |
| data-pipelines | Phân tách transform/I/O, logging, retry, notebook đúng hướng. Validator rất ngắn chỉ kiểm hai điều kiện, có thể gây hiểu lầm nếu gọi là nhận dữ liệu chưa tin cậy. | Ghi rõ giả định/giới hạn và dẫn sang validator chạy thật; không giả vờ snippet đã kiểm null/ngày/kiểu. |
| window-functions | Giữ chi tiết, phân biệt frame và có tie-break. Thiếu fixture/đáp án thực thi; query đầu với ngày trùng có hành vi peers cần được nhìn thấy. | Thêm fixture cùng timestamp và đường tới lab trích SQL trực tiếp từ bài mới. |
| query-optimization | Quy trình đo/đối soát và ví dụ fanout tốt. Hai khẳng định về độ chọn lọc index và COUNT/aggregate quá tuyệt đối; bitmap cũng không có ở mọi engine. | Đính chính covering index, hỗ trợ thứ tự, tối ưu COUNT tùy engine và phạm vi bitmap; bổ sung lab nhỏ, không hứa tăng tốc. |

## Nội dung mới, mỗi bài một mục tiêu

| Bài | Kiến thức đầu vào | Ví dụ/ca lỗi cụ thể | Kiểm chứng |
|---|---|---|---|
| b1-workspace-and-contracts | Hàm, dict, vòng lặp, ngoại lệ Python | ID "001", null/thiếu/dư, tiền chuỗi, ngày 30/02, timezone | Decimal snippet và các ca normalize trong test_b1.py |
| b1-ingestion-and-transactions | Contract trước đó | 12 dòng; duplicate/conflicting_id; lỗi sau hai insert; HTTP hai trang/429/400/cursor lặp | SQLite và HTTP loopback thật; rollback và replay có assertion |
| b1-sql-grain-and-null | Bảng 5 order đã nạp | 17000 đúng, 32000 do fanout; NOT IN 0 so với NOT EXISTS 2 | Sáu query có nhãn lab thực thi trực tiếp từ Markdown |
| b1-window-and-query-plan-lab | SELECT, group, join và NULL | RANGE 15000/15000; ROWS 10000/15000; tie-break kỹ thuật; covering index | Hai query window từ Markdown; không nhận plan là latency đã đo |

Hai learn mới có sáu step riêng, mỗi step đổi node/flow/focus, quiz ba câu và
diagram phù hợp với giải thích. Đã xem contact sheet mọi step desktop/mobile và
final dark; kết quả phía phải mobile có thể xem bằng scroll trong khung, không
tràn toàn trang. Phần này chỉ xác nhận hai learn mới, chưa phải năm learn cũ.

Path thêm chín lesson, giữ toàn bộ 17 ID cũ, đưa SQL nhập môn trước modeling/Spark.
Mỗi chapter B1 có checkpoint 7–8 dòng checklist và form 10 câu; mốc bậc 20 câu
còn yêu cầu tất cả tiêu chí thực hành. Form thủ công được dùng vì app chưa tự lọc
bậc hoặc khóa tiến trình. Các lesson path là hướng dẫn và liên kết, không nhét
bài giảng dài vào guide.

Deck mới 25 thẻ tập trung Git, cấu trúc JSON/dict, biểu diễn định danh, HTTP và
SQL nhập môn; giữ nguyên deck/front cũ. 50 câu nhập môn có 35 dễ/15 vừa/0 khó:
processing thêm 14/6/0, sql thêm 21/9/0. Mỗi câu có bốn lựa chọn và lời giải;
vị trí đáp án được luân phiên. Tổng domain vẫn chứa các câu nâng cao cũ nên không
dùng random toàn domain để thay cho form B1.

## Bằng chứng lô B1

- `practice/test_b1.py`: 5 test method, nhiều ca biên; chạy với ResourceWarning là lỗi vẫn đạt.
- `practice/runtime-evidence/b1/render-results.json`: 2 sơ đồ, 26 trạng thái desktop/mobile/dark, 2 kiểm chuyển động; 0 geometry issue và 0 page error.
- `practice/runtime-evidence/b1/revision-results.json`: giữ 352/352 ID thẻ, 124/124 ID câu hỏi, 17/17 ID path, 53/53 slug library và 5/5 learn cũ; 0 front/stem trùng sau chuẩn hóa trong data-eng.
- `practice/runtime-evidence/b1/url-results.json`: 8/8 URL trong phạm vi B1 trả HTTP 200 khi kiểm, có thể đổi về sau.
- `npm run validate` và `npm run content:check` đạt. Chưa seed, deploy hoặc kiểm database production.

Giới hạn: chưa chạy Spark, dbt, Airflow, Kafka, Flink hoặc cloud; chưa đo thời
lượng bằng người học thật. Không coi lab SQLite là kiểm chứng các engine đó.

## Các lô tiếp theo đã được yêu cầu

B2 modeling/storage → B3 ingestion/orchestration → B4 streaming/performance/
governance → B5 serving/AI/portfolio; sau đó en → fr → zh → de, rồi chuyên môn.
Giữ nguyên ID hiện có; nếu cần đính chính, ưu tiên sửa back/explanation/guide và
ví dụ. Không đưa lại các thẻ trùng đã loại ở ai-eng, không seed trong các lô review.

## Lô B2 đã hoàn tất

Đã đọc trọn data-modeling, storage-warehousing-and-formats, infrastructure và
specialized-technologies. Hai bài giữa có giải thích workload/ranh giới và giới
hạn hợp lý, giữ nội dung; hai bài còn lại được sửa như bảng upstream. Tổng đã
review sâu 10/53 bài đồng bộ và 6 bài lab mới; không suy ra 43 bài khác đã đạt.

- data-modeling: giữ trình bày grain, bridge, history; sửa static/historized ở Anchor Modeling, thêm nguồn và fixture chạy được.
- storage-warehousing-and-formats: giữ phân biệt file/table format và ranh giới ACID; lab mới bổ sung phép thử thực tế thay vì lặp lại cẩm nang.
- infrastructure: giữ so sánh DuckDB/Arrow/DataFusion và tiêu chí workload; không coi local engine là thay warehouse nhiều người dùng.
- specialized-technologies: sửa retention chung bảy ngày, tab YAML không hợp lệ, join cận trên NULL. Temporal SQL snippet được chạy trên mart thật; SQL time travel minh họa Spark trong bài chưa được chạy bằng Spark.
- star-schema-grain: bỏ luật cấm mọi chữ trong fact, mọi dimension phải nhỏ/có surrogate key, dim_date bắt buộc và star luôn nhanh. Rút ngắn caption FK sau xem ảnh để dễ theo mũi tên.
- scd-type-2: sửa MERGE thường không tự đóng/chèn một source row; phân biệt current/historical; late fact không đồng nghĩa phải sửa lịch sử dimension.
- medallion-lakehouse: bỏ quy tắc mọi lỗi đều quarantine và mọi consumer chỉ đọc gold; replay phụ thuộc raw còn đầy đủ trong retention.

11 back trong de-core-concepts được đính chính (giữ front/deck/ID): OLTP/OLAP,
Parquet, Avro, ORC, table format, schema enforcement/evolution, star, surrogate key,
additivity, lake/warehouse/lakehouse, compaction. Năm câu cũ được sửa option hoặc
explanation (OLAP, SCD2 NULL end, OBT, Avro compatibility, VACUUM safety), giữ stem.
20 câu thêm làm hai domain modeling/storage có 12/36/12 = 20%/60%/20% sau bổ sung.

Bằng chứng B2: 6 test method SQLite gồm phí sai1500/đúng1000, boundary, gap/overlap,
rebuild/rollback, historical fact bị current filter loại và SQL temporal từ bài
đồng bộ. Parquet/Avro/ORC đọc lại đúng từng record; DuckDB paid17000; Delta-rs
old5/current6, cast lỗi không commit, numeric string có thể được cast; Iceberg
old5/current6 và optional column có 6 NULL. Ghi phiên bản thực chạy trong
practice/runtime-evidence/b2/storage-results.json. Không chạy VACUUM, concurrent
writer, object storage cloud hay suy đoán tốc độ.

practice/runtime-evidence/b2/render-final.json tổng hợp 47 trạng thái của 3 sơ đồ,
3 kiểm chuyển động, 0 lỗi hình học/page error; source SHA hiện tại khớp. Đây là
render UI thật với API giả lập, không ghi D1. Revision report giữ toàn bộ ID cũ,
không có front/stem trùng chuẩn hóa. B2 có 9 lesson, 2 checkpoint và 1 mini-project;
form chapter/gate tách câu trong từng domain, mốc lý thuyết không bù sai thực hành.

## Lô B3 đã hoàn tất

Đã đọc chín bài: api-and-event-ingestion, cdc-with-debezium,
ingestion-cdc-and-streaming, managed-and-open-ingestion-tools, orchestration,
orchestrators-compared, transformation-and-processing, lifecycle-and-practice,
project-1-analytics-warehouse. Tổng 19/53 bài đồng bộ được review sâu, cộng 8 lab
mới; 34 bài còn lại không được coi là đã đạt chỉ vì validator chạy thành công.

| Bài | Kết luận và xử lý |
|---|---|
| API/event ingestion | Cursor không mặc định có snapshot isolation. Thay retry sketch bằng helper hỗ trợ HTTP-date, đóng response, giới hạn retry/wait/byte; thay webhook sketch bằng signed timestamp/body/ID, conflict và durable ack; fold từ chối event type chưa hỗ trợ. 6 test HTTP/logic chạy trực tiếp snippet. |
| CDC/Debezium | MERGE cũ xóa vô điều kiện trước so version và bỏ tombstone có thể gây stale delete/resurrect. Sửa version-aware tombstone và tie-break source_order; chạy chính SQL bằng DuckDB, 3 test. Synchronous replication/Kafka quorum được giới hạn theo fault model, không bảo đảm chống mọi lỗi. |
| Ingestion/CDC/streaming | Giữ so sánh snapshot/trigger/log capture; sửa full-scan không phải mọi nguồn và không suy delete từ extract thiếu/phạm vi đổi. |
| Managed ingestion tools | Sửa cách gọi mọi thành phần Airbyte là open source; link license FAQ. MAR theo distinct key/plan và history/delete rules, không suy từ tần suất sync. Thêm kiểm destination riêng qua dlt thật. |
| Orchestration | Giữ dependency, idempotency, backfill, side-effect boundary; bổ sung lab thật để có bằng chứng chặn publish. |
| Orchestrators compared | Bỏ superlative phổ biến/isolated mạnh nhất không có bằng chứng; không bắt chuyển tool ngay task thứ2; timezone tường minh, Mage không drop duplicate tùy ý. Các stub/cloud placeholder vẫn là minh họa, không được báo đã chạy. |
| Transformation/processing | Giữ functional/declarative, pushdown và lựa chọn workload; lab dbt kiểm SQL compile/type cùng full/incremental. |
| Lifecycle/practice | Giữ vòng phản hồi, ownership, portfolio và giới hạn vai trò; nối vào bằng chứng thay vì viết lại cẩm nang. |
| Project1 | Giữ grain/contract/đối soát; bổ sung raw cần giảm PII/quyền/retention, không mặc định giữ mọi payload vô hạn. |

Learn CDC sửa WAL/logical decoding, slot ack khác commit sink, snapshot vẫn cần
replay, timestamp không thay source position và delete cần version. Learn mới
b3-quality-gate-publish có6 step về candidate/check/publish và asset stale.
8 back cũ trong de-cdc-streaming/de-quality-orchestration được đính chính, giữ
front/ID. Thêm28 câu để hai domain streaming-cdc/orchestration-quality có
12/36/12=20%/60%/20%; form chapter/gate có danh sách ID rõ và điểm ≥70%.

Bằng chứng:8 test trigger CDC/quality/backfill,6 test API/fold/webhook,3 test SQL
MERGE. SQLite trigger là capture thật nhưng không phải PostgreSQL/Debezium.
Airflow3.4.0 chạy4 task thật qua dag.test trên WSL: capture retry2, nhánh thường
success; nhánh chất lượng lỗi validate1/publish0 upstream_failed. Đây là kiểm
local task SDK, không phải scheduler/cluster production. dbt1.12.8 thực thi8 lệnh,
5 data test, incremental=full-refresh và snapshot4/current3. dlt1.32.0 nạp từ HTTP
loopback tới DuckDB, replay giữ mọi field business, schema freeze giữ đích cũ;
Iceberg source dedup tường minh trước upsert, đọc lại đúng5 record/paid19000.
Snapshot dbt là observation time của ví dụ, không tự là business valid_time B2.

Evidence trong practice/runtime-evidence/b3. Render:2 diagram/30 states,2 motion,
0 geometry/page error; 25/25 URL của B2–B3 HTTP200 lúc kiểm. Giữ toàn bộ352 card
ID/124 question ID/17 path ID gốc; hiện377cards/222questions/33path/61library/8learn,
0 normalized duplicate front/stem. validate/content:check đạt; chưa seed/deploy.


## B4 — streaming, hiệu năng, governance (hoàn tất core local)

Đã đọc toàn văn15 bài đồng bộ được gán B4. Giữ các phần hữu ích; thêm2 bài lab
riêng để không biến path thành bài giảng hoặc chép lại cẩm nang.

| Bài | Quyết định sau review |
|---|---|
| Access control | Sửa sai sự thật FORCE không chặn superuser/BYPASSRLS; bỏ RBAC cấm tuyệt đối direct grant. Thay ví dụ thiếu role/grant bằng policy được runner trích thực thi; kết nối riêng từng analyst,12 denied checks. |
| Cloud storage/access | Giữ least privilege, lifecycle, restore test, cost. Không có cloud account/IAM test trong lô local, không báo đã đạt bài triển khai cloud. |
| Containers/Kubernetes | Sửa container dừng khác bị xóa, Docker instruction không luôn có filesystem layer; namespace/requests/Secret không tự là ranh giới bảo mật. Forbid chỉ cùng CronJob; docker history không đủ chứng minh không secret. Placeholder/digest rút gọn được đánh dấu. |
| Data quality/contracts | Thêm phản ví dụ SUM rỗng/NULL và cùng tổng sai từng key; giữ contract/severity, yêu cầu phạm vi/units/grain. Learn sửa Git/tooling/pass check không tự bảo đảm mọi dữ kiện đúng. |
| Quality tooling/observability | NULLIF tránh chia0, FULL OUTER bắt kỳ thiếu/NULL; profile chỉ đúng phạm vi mẫu; CAP/linearizability không đồng nghĩa semantic consistency. GX suite chưa là validation run; không gọi monitor mở tương đương toàn bộ SaaS. |
| DataOps/CI/IaC | Workflow gồm scripts/lock/profile triggers; phân biệt delivery/deployment. Placeholder deploy cần manifest/profile/runtime và bootstrap. Atomicity theo engine/catalog, revert code không rollback mọi dữ liệu; local state cho lab khác remote state cộng tác. |
| Encryption/KMS | Header aws:kms chưa buộc CMK cụ thể; require không là verify-full, có ngoại lệ root CA; KEK export tùy loại/dịch vụ; DEK cache làm số KMS unwrap khác số lần đọc. Không triển khai policy AWS trong lô này. |
| Event platforms | Sửa offset hết retention tùy auto.offset.reset, key ordering theo partition/config. Bỏ superlative registry và tin sở hữu doanh nghiệp dễ cũ; Fluss tiering đối chiếu docs chính thức. Không báo broker/registry đã chạy. |
| Governance/data products | Giữ owner/steward/classification/contract; federated governance không mặc định trung tâm đơn phương, RACI người triển khai phải là R. |
| Metadata/catalog/lineage | Phân biệt schema định danh với alias được chuẩn hóa thực tế; dataset lineage không tự có partition/snapshot. hash_verified NULL phải fail; certified không thay quyền. Xác minh Amundsen archived29/09/2026 bằng upstream. |
| Privacy/PII | Sửa random vault token vẫn join nếu ánh xạ ổn định, vaultless không chỉ đảo qua vault; hash không tự ẩn danh. DP sensitivity cần đơn vị/contribution. Bổ sung an toàn snapshot/orphan/writer, backup pending không gọi hoàn tất, ví dụ opt-out thiếu/NULL/chưa duyệt bị loại theo policy lab. Luật đối chiếu EUR-Lex/CPPA, không suy một SLA chung cho mọi yêu cầu. |
| Security/threat modeling | Hash chain cần anchor ngoài quyền sửa, không tự chống viết lại toàn bộ; audit giảm PII. Sổ DSR nêu nghĩa vụ/ngoại lệ thay câu xóa mọi thứ trong một tháng. |
| Flink/stream processing | Chu kỳ checkpoint không là SLA visibility; primary key connector không là uniqueness constraint engine; sửa cận dưới latency micro-batch sai, ghi execution modes theo Spark version; lab chỉ micro-batch4.3.0. |
| Streaming/recovery | Version redrive cần đủ thứ tự, timestamp không mặc định duy nhất; optimistic concurrency không thay điều phối writer và kiểm conflict đúng operation. |
| Query engines/performance | Giữ plan/actual, pushdown/caching/workload/CAP có phạm vi. Bài lab Spark kiểm plan, không biến fixture thành benchmark production. |

Bài mới b4-spark-watermark-lab dạy SparkSession/lazy/action trước khi dùng,
nối current orders B3; batchEU16000/APAC3000, BroadcastHashJoin/Exchange thật.
File source đặt file nguyên vẹn; append windows100/200/300,1late dropped,
window00:20 còn mở. Spark4.3.0/Java21 trên WSL; native Windows probe JVM đạt nhưng
đọc file lỗi Hadoop NativeIO nên không được tính đạt. Memory sink chưa chứng
minh restart hoặc Kafka/Flink/Iceberg sink đã chạy.

Bài mới b4-governance-privacy-lab dạy grant/current_user/session_user; PostgreSQL
16.15 thật chỉ Unix socket private,3 analyst connections,12 denied tests,owner
4→0 qua FORCE vàsuperuser/BYPASS vẫn4. SQLite chạy SQL export từ bài,1→0 sau
opt-out,missing/NULL/unapproved excluded. PyIceberg0.12.0 current2/historical4,
file cũ còn đọc được sau DELETE; physical erasure chưa chứng minh. SUM phản ví
dụ được chạy thật. Cloud/IdP/K8s/GX/Soda/Marquez và legal compliance chưa kiểm.

Sửa19 back cũ, giữ mọi front/deck ID; thêm28 câu(7medium/21hard),2library,
6pathlesson, không thêm deck/learn. Hai pool B4 mỗi30=3/12/15; domain processing
còn gồm B1 nên whole-domain không có tỷ lệ10/40/50. Form thủ công chapter10,
gate20(2/8/10), điểm≥70%, chưa có stage filter trong app. Mỗi chapter mới kết
checkpoint, projectB4 nối B3 và giữ asset stale rõ.

Evidence practice/runtime-evidence/b4:3 runtime JSON, source URL22/23HTTP200;
EUR-Lex trả202 ở GET script nhưng nội dung luật đã đối chiếu bằng web tool,
không ghi nhầm thành200. Learn data-quality-contracts đạt15states, không lỗi;
đã xem desktop contact sheet. Tổng8diagram hiện tại118states, hashes khớp tất
cả YAML (all-diagrams-current.json); mobile/dark checked geometry, không tuyên
bố đã đọc bằng mắt từng ảnh. Original352cards/124questions/17lessons/53articles/
5learn đều giữ ID; hiện377/250/39/63/8, normalized exact front/stem duplicates0.
Chưa seed/deploy. B5 và19 bài đồng bộ còn lại chưa được gọi hoàn tất.


## B5 — serving, AI có phạm vi và portfolio (core local hoàn tất)

Đã đọc toàn văn17 bài B5 và2 bài tổng quan/bản đồ đọc còn lại của B1: tổng53/53
bài đồng bộ đã review. Review không đồng nghĩa mọi ví dụ SaaS/cloud trong53 bài
đã được triển khai. Hai bài lab mới giữ riêng, tái dùng bài/lexical helper ai-eng
thay vì chép bài chung. Không sửa track ai-eng hoặc code app.

| Bài | Kết quả review |
|---|---|
| AI agents for data work | Giữ typed tools, server authorization, budget/retry/stop, read-draft baseline và duyệt tác động cao; không thêm agent framework. |
| Analytics approaches | Giữ contract/grain/non-additivity, ownership, cache theo quyền, reverse-ETL idempotency và đánh giá dự án mở; không viết lại cẩm nang. |
| Analytics serving/BI | Giữ chọn giao diện/consumer/metric/freshness; nối local metric/API/report, không báo BI SaaS đã chạy. |
| BI tools/self-service | Sửa nhận định mọi user filter Tableau chỉ là UI; Power BI RLS không áp workspace Admin/Member/Contributor; Superset không database firewall, không bật Jinja mặc định từ ví dụ. Phân biệt fixture report với BI tool thật. |
| Evaluation/observability | Giữ task-specific quality/policy/ops, version/baseline/gates/redaction; thêm lab24case có denominator, trace và chi phí thật/giả định riêng. |
| Headless BI/semantic | Bỏ superlative an toàn nhất, bổ sung server context được xác thực và cache policy/data version; service account cần điểm cưỡng chế. LookML thêm payment_status dimension trước filter tham chiếu; chưa chạy Looker/MetricFlow compiler. |
| Phase2 | Giữ8tuần và logic semantic/SQL/governance; đây là roadmap nguồn, không đồng nhất47lesson của app hoặc họcxong là đạt nghề. |
| Phase3 | Giữ RAG/extraction/review/eval/agentbounded; giữ thứ tự deterministic baseline trước LLM, không coi model call là mặc định mọi bước. |
| Professional development | Giữ portfolio có bằng chứng, review vai trò theo ngữ cảnh, tài liệu theo câu hỏi thay vì công cụ/chức danh; sách chỉ là nguồn bổ trợ. |
| Project2 Text2SQL | Giữ parser/role/timeout/metric/clarification/eval; link baseline serving thực thi. Fixturetyped requests chưa đáp ứng phần hiểu NL/model của dự án đầy đủ. |
| Project3 RAG | Giữ ACL trước retrieval/model, source/version/citation/update-delete/refusal; link lexical scope test, không gọi là vector index/generation benchmark. |
| Project4 extraction | Giữ schema/span/idempotency/sourceversion/humanreview theo uncertainty+impact; không tự tin model thay bằng chứng, không sửa JSON thành sự thật. Bài mở rộng chưa chạy OCR/LLM thật trong lô DE. |
| Project5 platform | Giữ continuity/grain/governance/operations, nguồn synthetic và ADR; nối chính B3publication/B4policy vào B5eval/trace/cost, không đổi dataset để né staleB2. |
| RAG pipeline | Giữ stage decomposition, lexical IDs, metadata/ACL, evidence; dẫn shared AI content thay nhân đôi bài embedding/injection. |
| Reverse ETL | NULL last_paid_at không tự là active; composable vẫn có bản sao/cache/đích. MD5 email không stable person ID/anonymization, ví dụ chưa kiểm verified flag và fanout. Bỏ tin sở hữu/tên gói dễ cũ; POST retry phải có idempotency/run lookup. |
| Semantic layer | Giữ metric contract/additivity/changeowner, nối4metric local; event_time là cơ sở fixture, không tự đổi sang paid_at. |
| Text2SQL | Giữ typed states/parser/role/bounds/metricoracle; nối engine-negative tests và current snapshot, không chỉ prefixSELECT. |
| Tổng quan | Giữ roadmap nguồn24tuần nhưng phân biệt curriculum5bậc trong app; bỏ mô tả static Markdown runtime nguồn như thể đó là learning-os. |
| Reading map | Giữ external references có provenance, xác minh upstreamREADME note content không ở repo; gộp hai nhãn trùng URL tableformat, ghi third-party notes không là docs chính thức engine. |

B5 thêm 2 bài library, 8 lesson, 30 câu hỏi (3/12/15), sửa 10 back trong
de-python-ai; không thêm deck hoặc learn. Toàn path có 9 chapter/47 lesson,
19 giờ 35 học và khoảng 46 giờ thực hành riêng. Mọi chapter kết bằng checkpoint;
project/gate bậc nằm ngay trước checkpoint chốt bậc. B5-SERVE có 10 câu (1/4/5),
B5-GATE có 20 câu (2/8/10); hai form thủ công không lặp ID.

run_b5.py đạt 24 fixture về quyền, kiểu, ngày, metric và kết quả. Mọi case không
answered đều không chạy SQL. Bảy truy vấn đối kháng bị từ chối; giới hạn công
việc/số dòng, cache giữa người dùng, thay đổi policy và thu hồi quyền đều đạt.
HTTP loopback thật trả 16000/3000 và 401 khi thiếu token. Lexical helper lọc HR
trước scoring; canary email/key tổng hợp không lọt trace. Baseline nhận typed
request, chưa đo hiểu ngôn ngữ tự nhiên, LLM, embedding, generation, OCR/CRM hay
BI tool thật. Không được dùng điểm fixture này làm model accuracy.

Runtime JSON ghi source hashes, trace và kịch bản chi phí giả định: 20 request
là 0.036 USD theo input/output và giá giả định đã nêu. Provider charge bằng 0 vì
không gọi provider; chi phí máy cá nhân/điện/nhân sự chưa được đo. Dashboard HTML
đạt kiểm desktop/mobile, không overflow hoặc page error; đã xem ảnh mobile.

Kiểm cuối: 28 unittest B1–B3 đạt; validate/content:check đạt; không có internal
library link gãy. 115/116 URL Markdown ngoài trả HTTP 200, EUR-Lex trả 202 được
ghi nguyên trạng. Mọi 8 diagram/118 trạng thái có hash YAML hiện hành. Giữ đủ
352 card ID, 124 question ID, 17 lesson ID, 53 library slug và 5 learn ID gốc;
hiện có 377/280/47/65/8. Exact normalized duplicate front/stem bằng 0.

## Kết luận cập nhật — 2026-12-06

Part 1 đã hoàn tất source-only. Ba cặp semantic duplicate mới được xử lý theo
duyệt: mỗi cặp giữ một câu và thay một câu, ghi old→new. Cùng ba migration đã
duyệt trước đó, manifest hiện có sáu lần thay ID; ID audit cho thấy 118/124 câu
gốc được giữ, chỉ sáu ID cũ nằm trong manifest bị thay, không có ID không duyệt
bị mất. Exact normalized duplicate front/stem bằng 0.

Review thủ công 5 cặp article similarity vượt ngưỡng không thấy mục tiêu học trùng;
8 đoạn boilerplate B5 đã được viết thành bridge riêng cho từng bài. Overlap career/
portfolio giữa `lifecycle-and-practice` và `professional-development` đã được
loại bằng cách tập trung bài lifecycle vào ứng phó freshness trễ và runbook bàn giao.

28 unit tests, 24/24 B5 fixtures, 8 diagrams/118 trạng thái và 65 library × 3 chế độ
(195 trạng thái) đạt. `validate` và `content:check` đạt. Không seed/deploy. Các sửa
đồng bộ cần chuyển về repo nguồn được ghi ở `upstream-fixes.md`.
