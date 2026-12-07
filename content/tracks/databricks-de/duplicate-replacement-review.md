# Đề xuất thay 16 câu trùng quyết định

Chưa áp dụng, chưa được duyệt. Đây là bản review để duyệt đổi ID; không phải blueprint hay nội dung đã nghiệm thu.

Giữ type, domain hiệu lực và difficulty của từng câu. ID được tính bằng domain cấp file, kể cả khi domain của câu khác domain file.

95 đề xuất hiệu lực trên 131 câu: 84 đề xuất trước + 16 bản thay thế − 5 bản cũ bị thay thế = 95; có 18 stem cần duyệt (2 trước + 16 mới). Các receipt trước được giữ nguyên.

## Bảng quyết định

| Thay câu | Giữ câu | ID cũ → mới (đề xuất) | Kỹ năng khác biệt |
|---|---|---|---|
| ingestion Q17 | ingestion Q2 | `s_0dcb0fa3200b6b86` → `s_713115f9c735098a` | Kiểm đủ dữ liệu nguồn trước rebuild, không chọn COPY retry behavior |
| ingestion Q15 | ingestion Q7 | `s_fc6c718c626270af` → `s_5606852395c609cd` | Phát hiện mark-before-effect làm mất tác dụng khi replay |
| ingestion Q24 | ingestion Q6 | `s_5e8bbda1cbf63647` → `s_e9dc6e05c36f4743` | Tách parse failure khỏi row-quality policy |
| ingestion Q26 | ingestion Q9 | `s_dee1fe795848ac39` → `s_68688754f3266399` | Kiểm option compatibility giữa classic và managed events |
| governance Q14 | governance Q4 | `s_6e832e5dc0595960` → `s_b5a727c93e0132d9` | Chẩn đoán quyền còn hiệu lực sau partial revoke |
| governance Q20 | governance Q6 | `s_67c209429093dd6a` → `s_8f820bd11a98fba7` | Phân biệt metadata visibility với data access |
| governance Q21 | governance Q12 | `s_b3add92779f3c098` → `s_8cb4e6265a4fc91f` | Viết null policy của constraint theo business rule |
| governance Q23 | governance Q11 | `s_4382bf5fa34c5c1b` → `s_7dba7b3fa50f1a9f` | Phân biệt phân loại PII với enforcement |
| productionizing Q16 | productionizing Q10 | `s_03b1e7980b4d2885` → `s_736ec2294e134646` | Phân biệt fallback value với measurement |
| productionizing Q20 | productionizing Q11 | `s_bf3d0f9c61d46d0a` → `s_4541a7bd7cbf1776` | Suy trạng thái downstream khi mọi parent bị excluded |
| productionizing Q2 | ingestion Q20 | `s_517d05b1c5c4d1c5` → `s_7109e66f037f8fa9` | Nhận diện transaction boundary khi quality validation thất bại |
| processing Q27 | processing Q8 | `s_cb2574af9baa11be` → `s_24679de19ae76490` | Truy cập mảng an toàn mà không đổi grain |
| platform Q20 | platform Q5 | `s_e2b8345f39781320` → `s_fcca23dc6fc68b82` | Phân biệt Photon enablement với coverage/performance thực |
| platform Q22 | platform Q12 | `s_b534a2b2110efdf8` → `s_e5be1d8859e6c8ca` | Phân biệt thay metadata keys với physical reclustering |
| platform Q16 | governance Q9 | `s_c8a62eb0925128a8` → `s_878b63b994c42d0f` | Suy quyền còn thiếu cho một thao tác volume cụ thể |
| productionizing Q24 | platform Q3 | `s_d8212bd58fc570f4` → `s_3b2ee5d95ed3736e` | Tách DBU của workload khỏi cloud bill của idle pool |

## ingestion Q17

**Cũ:** What does COPY INTO do when it is run again on a folder where some files were already loaded?

**Đề xuất:** A streaming table contains 100 rows loaded from immutable source files. A storage lifecycle policy removes files containing 80 of those rows, and no replay archive exists. What should an engineer conclude before requesting a full refresh?

1. The full refresh cannot reconstruct all 100 rows from the remaining source files; the missing history must be recovered or the loss accepted explicitly
2. A full refresh always preserves all existing target rows and adds only the remaining source rows
3. The checkpoint contains complete copies of the deleted source records
4. Running OPTIMIZE recreates the deleted source files

**Đáp án:** 1. Full refresh streaming table xóa/rebuild target theo nguồn còn khả dụng và reset flow state; không là kho lưu toàn bộ source records. Nguồn chỉ còn20 rows nên không được hứa dựng lại đủ100 nếu80 rows không còn archive. Cần khôi phục lịch sử hoặc chốt rõ phạm vi mất dữ liệu trước thao tác; OPTIMIZE/checkpoint không thay source backup. Chưa chạy managed full refresh trong lô review.

Canonical ingestion Q2 kiểm file-load idempotency; câu mới kiểm giới hạn khôi phục khi source đã hết retention.

Giữ domain `ingestion`, difficulty 1; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/ldp/updates).

## ingestion Q15

**Cũ:** An Auto Loader job must process all files currently in the landing folder, then stop so the cluster can shut down, while still remembering which files were processed. Which trigger should be used?

**Đề xuất:** A custom ingestion callback commits a 'batch completed' flag before writing the target. It crashes between these two actions. On replay, it skips every batch with that flag. What is the defect?

1. The callback must increase the number of shuffle partitions
2. The pre-written flag can cause missing target effects to be skipped; completion needs a supported atomic or idempotent protocol tied to confirmed sink effects
3. The checkpoint automatically fills in the missing target rows
4. A flag committed before the target guarantees end-to-end exactly-once delivery

**Đáp án:** 2. Flag đã commit không chứng minh sink effect đã có. Nếu crash trước target rồi replay chỉ nhìn flag, rows có thể mất mà callback vẫn báo đã xử lý. Cần thiết kế transaction/idempotent receiver/reconciliation theo sink hỗ trợ, không giả định mọi external call và ledger có cùng transaction. SQLite reference chỉ tái hiện lỗi mark-before-effect và một protocol cùng transaction cục bộ, không chứng minh Databricks/custom API đã triển khai exactly-once.

Canonical ingestion Q7 kiểm chọn AvailableNow; câu mới kiểm correctness của completion protocol, không đổi trigger name.

Giữ domain `ingestion`, difficulty 2; cách kiểm: `local-reference-and-official-document`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/structured-streaming/foreach).

## ingestion Q24

**Cũ:** Which Auto Loader option makes JSON and CSV columns be inferred as real data types (int, timestamp) instead of STRING?

**Đề xuất:** An ingestion query uses strict CAST(raw_amount AS DOUBLE) before an expectation checks amount >= 0. A record contains raw_amount = 'N/A', and ANSI cast errors are enabled. Why is changing the expectation to DROP ROW not sufficient by itself?

1. DROP ROW disables the input parser and therefore cannot read numbers
2. Every expectation must be replaced with a primary key
3. The cast can fail before a result row reaches the expectation; parsing and invalid-value handling must be designed explicitly, for example with supported try_cast plus a validity rule or quarantine
4. Enabling file notifications converts N/A into zero

**Đáp án:** 3. Upstream strict CAST có thể ném lỗi trước khi quality rule đánh giá row kết quả. DROP không tự biến exception thành rejected row. Supported try_cast có thể trả NULL, nhưng vẫn cần explicit validity/null policy và quarantine/metrics khi phù hợp; không tự coi NULL là tiền0. Native DuckDB reference kiểm cast/try_cast logic, chưa chạy Lakeflow expectation với DBR ANSI engine.

Canonical ingestion Q6 chọn inferColumnTypes cho reader; câu mới kiểm exception upstream và đường xử lý dữ liệu không parse được.

Giữ domain `ingestion`, difficulty 2; cách kiểm: `local-reference-and-official-document`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/sql/language-manual/functions/try_cast), [Tài liệu 2](https://docs.databricks.com/aws/en/ldp/expectations).

## ingestion Q26

**Cũ:** An Auto Loader stream in directory listing mode is slow because the source folder has an enormous number of files. What is a recommended fix?

**Đề xuất:** An Auto Loader stream is explicitly configured with cloudFiles.useManagedFileEvents = true on a supported external location. An engineer copies cloudFiles.backfillInterval = '1 day' from an older classic-notification example. What is the appropriate configuration review?

1. Do not use backfillInterval with managed file events; follow the managed-events backfill behavior and its documented monitoring requirements
2. Delete the checkpoint every day to perform the backfill
3. Keep both options because all classic-notification options apply unchanged to managed file events
4. Set COPY_OPTIONS force=true to make managed events work

**Đáp án:** 1. Reference hiện hành nói không dùng cloudFiles.backfillInterval khi useManagedFileEvents=true; managed events có behavior/backfill do dịch vụ quản lý. Không suy mode events là không bao giờ listing hoặc mọi classic option dùng lại nguyên. Cần supported runtime/location/quyền, theo dõi completeness và recovery instructions; xóa checkpoint hay COPY force không sửa compatibility này. Chưa chạy Auto Loader cloud service.

Canonical ingestion Q9 chọn event discovery để giảm listing cost; câu mới kiểm tổ hợp options không nên dùng cùng nhau.

Giữ domain `troubleshooting`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/spark/api-options).

## governance Q14

**Cũ:** A group is granted SELECT on the schema main.sales. A new table main.sales.returns is created afterwards. Can the group query it?

**Đề xuất:** The analysts group has SELECT on schema main.sales and the required usage privileges. An administrator revokes a separate SELECT grant on main.sales.orders, but the group can still query orders. No row filter, deny policy or other grant changes. What explains this?

1. REVOKE always takes seven days to become effective
2. The schema-level SELECT still grants access; revoking the table grant does not negate inherited access, so the effective grant paths must be reviewed
3. Unity Catalog ignores all REVOKE statements on managed tables
4. Running VACUUM is required before SELECT can be revoked

**Đáp án:** 2. Direct grant ở bảng và inherited schema grant là các đường cấp quyền khác nhau. Thu hồi direct SELECT không tự tạo DENY phủ schema-level access. Rà group memberships/parent grants và thiết kế scope đúng; không tùy tiện thu hồi schema grant rộng nếu ảnh hưởng bảng khác chưa được duyệt. Câu không giả lập policy engine UC bằng SQLite.

Canonical governance Q4 kiểm bảng mới thừa hưởng quyền; câu mới kiểm thu hồi grant không đồng nghĩa chặn mọi access path.

Giữ domain `governance`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/permissions-concepts).

## governance Q20

**Cũ:** A data engineer must find which columns of downstream tables are derived from the column raw.crm.customers.email. Which Unity Catalog capability helps?

**Đề xuất:** An analyst has BROWSE on catalog main and can discover the name, description and tags of main.hr.salaries. The analyst also has USE CATALOG and USE SCHEMA but no SELECT, ownership or other data-access grant. Why can discovering the table coexist with a denied SELECT?

1. BROWSE automatically grants SELECT only after the table is optimized
2. Seeing metadata proves the SELECT error is a file-format problem
3. USE SCHEMA alone authorizes reading all salaries
4. BROWSE permits metadata discovery without granting access to the underlying data

**Đáp án:** 4. BROWSE phục vụ discovery/metadata, không tự cấp SELECT. Đã có usage privileges vẫn cần data privilege tương ứng; không nhầm nhìn thấy tên/tag với đọc được records. Việc request/cấp SELECT sau đó phải theo scope được duyệt. Đây là permission reasoning theo tài liệu, chưa kiểm người dùng thật trong UC.

Canonical governance Q6 hỏi lineage impact analysis; câu mới kiểm semantics BROWSE/SELECT, không hỏi công cụ lineage.

Giữ domain `governance`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference).

## governance Q21

**Cũ:** Which Delta table constraint is actually enforced on write in Databricks?

**Đề xuất:** A Delta table's quantity column is nullable. The business rule explicitly permits NULL (unknown), zero and positive values but rejects negative values. Which CHECK expression states that policy explicitly?

1. quantity < 0
2. quantity IS NOT NULL AND quantity >= 0
3. quantity IS NULL OR quantity >= 0
4. quantity = NULL OR quantity < 0

**Đáp án:** 3. IS NULL OR >=0 chấp nhận unknown và non-negative theo policy đã nêu. IS NOT NULL AND >=0 loại unknown nên khác yêu cầu; =NULL không là kiểm NULL đúng. Native delta-rs fixture đã kiểm predicate này nhận NULL và từ chối-1; không suy NULL behavior của CHECK trên mọi SQL engine hay Lakeflow expectation đều giống nhau. Giữ domain transformation của câu gốc.

Canonical governance Q12 chọn enforced constraint để chặn negative write; câu mới phân biệt NULL hợp lệ với invalid negative bằng predicate cụ thể.

Giữ domain `transformation`, difficulty 1; cách kiểm: `existing-native-delta-receipt`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/tables/constraints).

## governance Q23

**Cũ:** A security analyst needs a queryable audit trail of who accessed which tables. Where should they look?

**Đề xuất:** A table owner adds the ordinary tag pii = true to an email column. Existing readers already have SELECT. No mask, row filter or matching ABAC policy is configured. What does the tag alone guarantee about the values returned to those readers?

1. It does not by itself mask or deny the values; an applicable enforcement policy must be configured
2. It automatically replaces every email with an encrypted string
3. It immediately revokes every reader's SELECT privilege
4. It prevents readers from saving any query results

**Đáp án:** 1. Tag phân loại thông thường là metadata, không tự thành row/column access policy hoặc encryption. Phải cấu hình supported mask/filter/ABAC cùng identity/grants đúng để enforcement; đề đã nói không có matching policy. Không hứa metadata tag chống export. Khác câu audit-source cũ: đây là phân biệt labeling và protection, không chọn system.access.audit.

Canonical governance Q11 hỏi nơi tra audit; câu mới kiểm tag không tự tạo policy bảo vệ dữ liệu.

Giữ domain `governance`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/data-governance/unity-catalog/tags), [Tài liệu 2](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks).

## productionizing Q16

**Cũ:** Task ingest computes a row count and task validate must use it within the same run. How should the value be passed?

**Đề xuất:** A Python notebook consumer calls dbutils.jobs.taskValues.get(taskKey='ingest', key='rows', default=0). The ingest task exists, but a bug prevented it from setting rows. Why does the returned zero not prove that zero rows were ingested?

1. Task values are always strings, so every zero means a type error
2. Zero is the configured fallback for a missing key; validate the producer/key contract and handle missing values explicitly instead of treating the fallback as observed data
3. A returned default automatically reruns the producer
4. Increasing the cluster size makes the missing key appear

**Đáp án:** 2. default=0 trả giá trị khi key thiếu trong task được tìm thấy; nó không đo dữ liệu source. Cần sửa contract/dependency/key và xử lý missing theo policy thay im lặng coi0 là observation. API keyword là default, không defaultValue; debugValue phục vụ notebook ngoài job và là khái niệm khác. Chưa chạy taskValues trong Databricks Jobs thật.

Canonical productionizing Q10 hỏi cách truyền row count; câu mới kiểm lỗi contract khi giá trị đó chưa được producer ghi.

Giữ domain `jobs`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/dev-tools/databricks-utils).

## productionizing Q20

**Cũ:** A team wants a job to start when new files arrive in a Unity Catalog volume, without polling code. Which feature fits?

**Đề xuất:** A cleanup task in a Lakeflow Job depends on tasks A and B and uses Run if = All done. Both A and B finish with the Excluded result state. Under the documented all-dependencies-excluded rule, what happens to cleanup?

1. It must run because All done overrides every exclusion rule
2. It changes the result of A and B to Failed
3. It is also excluded; All done is not an unconditional guarantee that cleanup executes on every path
4. It creates a new file-arrival trigger

**Đáp án:** 3. Khi mọi dependencies excluded, task cũng excluded bất kể Run if condition. All done không thay mọi cancellation/exclusion/reconciliation behavior. Thiết kế cleanup cần cover paths và quan sát run states thực, không chỉ chọn label. Canonical Q11 vẫn kiểm file-arrival selection; câu mới kiểm control-flow exception, không phải trigger khác tên.

Khác canonical file-arrival Q11 và khác Q14 chọn All done sau success/failure thông thường: case mới kiểm ngoại lệ all-excluded.

Giữ domain `jobs`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/jobs/run-if).

## productionizing Q2

**Cũ:** A pipeline defines:

CONSTRAINT valid_amount EXPECT (amount > 0) ON VIOLATION DROP ROW

What happens to records where amount <= 0?


**Đề xuất:** In a triggered Lakeflow pipeline, two independent flows write different tables. Flow B has committed its output. Flow A then fails an expect_or_fail validation. Which conclusion is justified about B?

1. B's committed output must be rolled back because every pipeline update is one multi-table transaction
2. B must be converted into a materialized view before the failure can be reported
3. The expectation failure deletes the entire external source
4. The failure does not by itself establish rollback of B; independent committed output can remain, so recovery must respect the actual flow/table transaction boundaries

**Đáp án:** 4. Expectation fail không tạo một transaction chung cho mọi independent flows/table writes. Trong triggered pipeline, failure một flow không tự làm parallel flows khác thất bại; không suy B đã commit sẽ rollback. Cần xem states/outputs và recovery contract thật. Chưa chạy Lakeflow runtime; không gọi SQLite/Delta two-table examples là kiểm orchestration UC.

Canonical ingestion Q20 chọn DROP ROW để tiếp tục flow; câu mới kiểm tác động lên independent committed output, không chỉ chọn một trong ba action names.

Giữ domain `transformation`, difficulty 1; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/ldp/expectations).

## processing Q27

**Cũ:** A table has a column tags of type ARRAY<STRING>. Which query returns one row per tag?

**Đề xuất:** With ANSI array-index errors enabled, a table has three rows whose tags arrays are ['a','b'], [], and NULL. Which expression returns the first element when present, otherwise NULL, while preserving one result row per input row?

1. tags[0]
2. element_at(tags, 0)
3. explode_outer(tags)
4. get(tags, 0)

**Đáp án:** 4. get(tags,0) là safe zero-based access trên engine hỗ trợ, cho a/NULL/NULL và giữ3 rows. tags[0] có thể lỗi ở empty array khi ANSI bật; element_at index0 không hợp lệ; explode_outer đổi grain và fixture ra4rows. Native Spark4.3 fixture đã kiểm get/ANSI empty-index và outer cardinality; chưa chứng minh mọi runtime cũ đều có cùng API support.

Canonical processing Q8 yêu cầu explode một row mỗi item; câu mới đòi giữ cardinality và xử lý empty/NULL, không chọn explode lại.

Giữ domain `transformation`, difficulty 2; cách kiểm: `existing-native-spark-receipt`.

Nguồn: [Tài liệu 1](https://spark.apache.org/docs/4.3.0/api/sql/index.html#get).

## platform Q20

**Cũ:** Which Databricks workload type is MOST appropriate for BI tools connecting over JDBC/ODBC to run SQL on lakehouse tables?

**Đề xuất:** A query uses an operation that the current Photon support matrix does not accelerate. What is the appropriate interpretation when reviewing execution and performance?

1. Supported fallback can execute that operation in Spark; do not assume the whole workload is Photon-native or faster without inspecting the profile and measuring it
2. Photon must convert the table to a proprietary file format
3. Every unsupported operation changes the business query result by definition
4. The Photon checkbox guarantees that no Spark execution is possible

**Đáp án:** 1. Photon có support/fallback boundaries; API compatibility không hứa mọi operation chạy native hoặc mọi query nhanh/rẻ hơn. Xem query profile/actual plan, output correctness và representative cost/runtime. Không gọi native OSS Spark lab là benchmark Photon. Câu giữ lại platform Q5 vẫn chọn SQL endpoint cho BI, không trùng quyết định fallback này.

Khác canonical SQL warehouse Q5; khác Q4 định nghĩa Photon vì case mới kiểm điều kiện fallback và cách đọc profile.

Giữ domain `platform`, difficulty 1; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/compute/photon).

## platform Q22

**Cũ:** A company wants the lowest-maintenance way to keep Unity Catalog managed tables compacted and vacuumed. Which option fits?

**Đề xuất:** On a supported Delta table using manually chosen liquid-clustering keys, an engineer changes the keys with ALTER TABLE ... CLUSTER BY. No write or maintenance operation has run afterwards. What should the engineer assume about historical data files?

1. All old data files have already been physically rewritten as part of the metadata change
2. Changing the keys does not by itself rewrite all historical files; use the documented supported reclustering procedure when that rewrite is required
3. The change automatically runs VACUUM RETAIN 0 HOURS
4. The table no longer needs any data files

**Đáp án:** 2. Đổi clustering metadata không tự reorganize toàn bộ existing data. Future writes/OPTIMIZE behavior và full reclustering còn theo supported runtime/table feature; kiểm docs như OPTIMIZE FULL khi phù hợp và đo cost/benefit. Không cam kết mọi key change miễn phí hoặc không bao giờ rewrite. Chưa chạy DBR liquid-clustering operation trong lô.

Canonical platform Q12 chọn predictive maintenance; processing Q7 chọn liquid clustering theo workload. Câu mới kiểm trạng thái file sau ALTER, không chọn lại tên feature.

Giữ domain `troubleshooting`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/tables/clustering), [Tài liệu 2](https://docs.databricks.com/aws/en/tables/operations/optimize).

## platform Q16

**Cũ:** A team stores raw PDF files and wants them governed by Unity Catalog permissions and accessible on any UC-enabled compute with a path like /Volumes/... Which should they use?

**Đề xuất:** A non-owner user on supported Unity Catalog compute has USE CATALOG, USE SCHEMA and WRITE VOLUME on a volume, but no READ VOLUME and no other applicable grants or policies. Which additional volume privilege is required to create or update files under the documented operation permissions?

1. MODIFY on an unrelated table
2. No additional privilege; WRITE VOLUME alone includes all read permissions
3. CREATE TABLE on every schema in the metastore
4. READ VOLUME, because file create/update/delete operations require both READ VOLUME and WRITE VOLUME plus the parent usage privileges

**Đáp án:** 4. Volume operation table hiện yêu cầu cả READ VOLUME/WRITE VOLUME và usage privileges cho create/update/delete files. Đề đã loại owner/inherited/other policy paths nên thiếu READ là điểm cần sửa. Không cấp ALL hoặc chuyển DBFS root để né quyền. Đây là documented permission case, chưa test actual UC principal.

Canonical governance Q9 chỉ chọn object volume cho file; câu mới kiểm least privileges và loại bỏ claim any UC-enabled compute của stem cũ.

Giữ domain `governance`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/volumes/privileges).

## productionizing Q24

**Cũ:** Which setup is typically cheapest and cleanest for a nightly production job on classic compute?

**Đề xuất:** A classic instance pool keeps idle VMs ready, but no cluster is currently using them. Which cost assumption should a job owner avoid?

1. The instance provider may still bill for those idle VMs
2. Idle pool instances must always be treated separately from active cluster workload usage
3. No active cluster means the idle pool VMs have no cost at all
4. Pool capacity and idle settings affect the cost and startup trade-off

**Đáp án:** 3. Không active cluster không làm mọi pool cost về0: Databricks không tính DBU cho idle pool instances theo docs, nhưng instance-provider billing vẫn áp dụng. Theo dõi capacity/idle termination và workload needs; không dùng điều này như live price quote hay kết luận pool luôn tốt/xấu hơn serverless. Khác canonical platform Q3 chọn job compute thay interactive shared cluster.

Không chọn lại jobs compute cho nightly job; case mới kiểm tài nguyên vẫn tốn tiền khi job/cluster không chạy.

Giữ domain `jobs`, difficulty 2; cách kiểm: `official-document-only`.

Nguồn: [Tài liệu 1](https://docs.databricks.com/aws/en/lakehouse-architecture/cost-optimization/best-practices).

## Bằng chứng và giới hạn

- SQLite: flag commit trước effect làm replay bỏ sót và target có 0 effects; transaction cùng database rollback cả hai bảng, retry/replay chỉ giữ 1 effect.
- DuckDB: CAST N/A báo lỗi; TRY_CAST trả NULL; rule tường minh chỉ nhận 12.5, loại N/A, -2 và NULL. Đây là policy của fixture, không áp cho mọi cột nullable.
- Tái dùng receipt Delta NULL CHECK và Spark array đã chạy, không chạy lại hay gán chúng cho DBR. Hash receipt được gắn trong ledger mới.
- Đã đọc đối chiếu stem của toàn bộ 131 câu để thiết kế kỹ năng khác; kiểm duy nhất stem/ID không chứng minh không trùng ý toàn bộ ngân hàng tương lai.
- Các quy tắc dịch vụ được đối chiếu tài liệu chính thức. Chưa chạy managed Auto Loader, Lakeflow, Photon hoặc UC principal thật.
- Nguồn dạy vẫn chứa 16 cặp trùng vì chưa được phép đổi ID. 24 đề xuất archive thẻ cũng chưa áp dụng; key-facts còn vấn đề kích thước deck cần blueprint.

## Toàn bộ stem đang chờ duyệt

| Câu | ID cũ | ID đề xuất |
|---|---|---|
| processing Q6 | `s_d2975188bd2fdc0b` | `s_7921201046badef5` |
| ingestion Q15 | `s_fc6c718c626270af` | `s_5606852395c609cd` |
| ingestion Q24 | `s_5e8bbda1cbf63647` | `s_e9dc6e05c36f4743` |
| ingestion Q26 | `s_dee1fe795848ac39` | `s_68688754f3266399` |
| governance Q10 | `s_3034a7e956fab8b5` | `s_b47a4ec5e9646186` |
| productionizing Q24 | `s_d8212bd58fc570f4` | `s_3b2ee5d95ed3736e` |
| processing Q27 | `s_cb2574af9baa11be` | `s_24679de19ae76490` |
| ingestion Q17 | `s_0dcb0fa3200b6b86` | `s_713115f9c735098a` |
| governance Q14 | `s_6e832e5dc0595960` | `s_b5a727c93e0132d9` |
| governance Q20 | `s_67c209429093dd6a` | `s_8f820bd11a98fba7` |
| governance Q21 | `s_b3add92779f3c098` | `s_8cb4e6265a4fc91f` |
| governance Q23 | `s_4382bf5fa34c5c1b` | `s_7dba7b3fa50f1a9f` |
| productionizing Q16 | `s_03b1e7980b4d2885` | `s_736ec2294e134646` |
| productionizing Q20 | `s_bf3d0f9c61d46d0a` | `s_4541a7bd7cbf1776` |
| productionizing Q2 | `s_517d05b1c5c4d1c5` | `s_7109e66f037f8fa9` |
| platform Q20 | `s_e2b8345f39781320` | `s_fcca23dc6fc68b82` |
| platform Q22 | `s_b534a2b2110efdf8` | `s_e5be1d8859e6c8ca` |
| platform Q16 | `s_c8a62eb0925128a8` | `s_878b63b994c42d0f` |
