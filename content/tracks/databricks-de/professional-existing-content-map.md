# Ánh xạ nguồn hiện có → Professional (đề nghị)

48 mục nguồn, mỗi bank có bảng từng câu bên dưới. Mapping domain đã áp dụng cho 131 câu legacy và 19 path lesson; stage mapping còn là đề xuất. Mapping domain không đổi stem nên giữ ID, nhưng không xác nhận đáp án/nội dung legacy đã đạt chuẩn Professional. Đã nghiệm thu riêng 40 câu mới trong `questions/data-modeling.yaml`, đủ bank B1 modeling theo độ khó/type mục tiêu. Bản đồ bậc vẫn chưa áp dụng lên toàn track.

### Batch B2 ingestion — 2026-12-06

Đã thêm `questions/ingestion-b2.yaml` với 40 câu mới, đúng 20/16/4 easy/medium/hard và 6 multi. Cùng 9 legacy ingestion candidate (Q1, Q3, Q4, Q5, Q11, Q13, Q16, Q23, Q25) và platform Q23 tạo đúng target B2 50 câu/8 multi; Governance Q10 bị loại khỏi phép tính vì premise nói Delta Sharing không copy data sang partner là sai và stem migration chưa được duyệt. Không đổi ID legacy. Lexical triage so 40 câu mới với 171 câu cùng track; exact stem 0/collision 0. Đã xem 30 tín hiệu similarity cao nhất; các cặp gần nhất kiểm các mục tiêu khác nhau (ví dụ `none` vs `failOnNewColumns`, byte vs file rate limit, discovery completeness vs cleanup). Triage không chứng minh mọi cặp còn lại không trùng ngữ nghĩa; cần review lại khi active question pool được tách.

Path ingestion có 12 lesson/300 phút, gồm 7 lesson và project mới; bài đọc chi tiết là `library/professional-b2-ingestion-playbook.md`. Local SQLite fixture đạt replay, provenance và count oracle; chưa kiểm Databricks Runtime/Auto Loader/Delta/cloud permissions. Path audit: 40 lesson toàn track, 1.190 phút, đủ 9 domain, 54 URL ngoài HTTP 200, 22 resource nội bộ, unresolved 0.

| Loại | ID/file | Tên | Bậc | Domain đề nghị |
|---|---|---|---|---|
| path | exam-and-lakehouse | Đề cương thi và kiến trúc lakehouse | B1 | data-modeling |
| path | compute | Các loại compute | B3 | code-processing |
| path | medallion-git | Medallion architecture và Git folders | B1 | data-modeling |
| path | auto-loader | Auto Loader | B2 | ingestion |
| path | auto-loader-schema | Schema inference và evolution | B2 | ingestion |
| path | copy-into-read-files | COPY INTO và read_files | B2 | ingestion |
| path | triggers-checkpoints | Trigger và checkpoint trong Structured Streaming | B3 | code-processing |
| path | delta-basics | Delta Lake, history và time travel | B1 | data-modeling |
| path | merge-cdf | MERGE và Change Data Feed | B3 | code-processing |
| path | table-maintenance | OPTIMIZE, VACUUM, liquid clustering | B5 | optimization |
| path | complex-types | Dữ liệu lồng nhau và higher-order functions | B3 | manipulation |
| path | declarative-pipelines | Lakeflow Declarative Pipelines | B3 | code-processing |
| path | expectations-cdc | Expectations và AUTO CDC | B3 | code-processing |
| path | jobs | Lakeflow Jobs | B3 | code-processing |
| path | bundles-triggers | File arrival trigger và Asset Bundles | B6 | debug-deploy |
| path | unity-catalog | Unity Catalog và phân quyền | B4 | governance |
| path | storage-volumes | External location, volume và constraint | B4 | security-compliance |
| path | masks-lineage-audit | Row filter, column mask, lineage và audit | B4 | security-compliance |
| path | delta-sharing | Delta Sharing | B2 | ingestion |
| learn | asset-bundles-cicd | Asset Bundles và CI/CD | B6 | debug-deploy |
| learn | auto-loader-ingestion | Auto Loader ingestion | B2 | ingestion |
| learn | delta-transaction-log | Delta transaction log | B1 | data-modeling |
| learn | lakeflow-pipelines-expectations | Lakeflow pipelines và expectations | B3 | manipulation |
| learn | unity-catalog-governance | Unity Catalog governance | B4 | governance |
| library | asset-bundles-and-cicd | Databricks Asset Bundles và CI/CD | B6 | debug-deploy |
| library | auto-loader-and-copy-into | Auto Loader và COPY INTO | B2 | ingestion |
| library | cost-and-cluster-choices | Chi phí và lựa chọn compute | B5 | optimization |
| library | delta-lake-essentials | Delta Lake essentials | B1 | data-modeling |
| library | exam-overview-and-prep | Kỳ thi Databricks Data Engineer Professional và cách chuẩn bị | B1 | data-modeling |
| library | jobs-and-workflows | Jobs và Workflows (Lakeflow Jobs) | B3 | code-processing |
| library | lakeflow-declarative-pipelines | Lakeflow Declarative Pipelines | B3 | code-processing |
| library | medallion-architecture | Medallion architecture | B1 | data-modeling |
| library | pyspark-dataframe-essentials | PySpark DataFrame essentials | B3 | manipulation |
| library | spark-sql-cheat-sheet | Spark SQL cheat sheet | B3 | manipulation |
| library | structured-streaming-basics | Structured Streaming cơ bản | B3 | code-processing |
| library | unity-catalog-essentials | Unity Catalog essentials | B4 | governance |
| deck | dbx-delta-lake | Delta Lake chuyên sâu | B1 | data-modeling |
| deck | dbx-ingestion-pipelines | Ingestion và Lakeflow Declarative Pipelines | B2 | ingestion |
| deck | dbx-jobs-production | Jobs, Bundles và productionizing | B6 | debug-deploy |
| deck | dbx-key-facts | Databricks key facts | B1 | data-modeling |
| deck | dbx-platform-workspace | Nền tảng Databricks và workspace | B3 | code-processing |
| deck | dbx-spark-processing | Spark SQL, PySpark và Structured Streaming | B3 | manipulation |
| deck | dbx-unity-catalog | Unity Catalog và governance | B4 | governance |
| bank | governance | governance | B2, B3, B4, B5 | governance, ingestion, manipulation, monitoring, security-compliance |
| bank | ingestion | ingestion | B2, B3, B5, B6 | code-processing, debug-deploy, ingestion, manipulation, optimization |
| bank | platform | platform | B1, B2, B3, B4, B5, B6 | code-processing, data-modeling, debug-deploy, governance, ingestion, monitoring, optimization, security-compliance |
| bank | processing | processing | B1, B3, B5, B6 | code-processing, data-modeling, debug-deploy, manipulation, monitoring, optimization |
| bank | productionizing | productionizing | B3, B4, B5, B6 | code-processing, debug-deploy, manipulation, optimization, security-compliance |

## 131 câu: mục tiêu phù hợp chưa đồng nghĩa được nghiệm thu

Các dòng foundation-only giữ làm tiên quyết; không tính vào pool Professional. Candidate còn cần sửa nội dung/kiểm đáp án và scope; dòng trùng chờ quyết định không tính vào sàn tái dùng có điều kiện.

| Bank/câu | ID | Stem | Domain / bậc | Vai trò | Trùng chờ thay |
|---|---|---|---|---|---|
| governance #1 | s_396bee89a2d031ff | In Unity Catalog, what is the fully qualified name format for a table? | governance / B4 | foundation-only | False |
| governance #2 | s_fe9cd51e15ce5831 | An analyst group must be able to query main.sales.orders and nothing more. Which set of privileges is the minimum required? | security-compliance / B4 | outline-alignment-candidate | False |
| governance #3 | s_09960550b7a0e9e5 | Which statement grants the group data-analysts read access to the table main.sales.orders? | security-compliance / B4 | foundation-only | False |
| governance #4 | s_481bceab7fa54328 | A data steward grants SELECT on the schema main.finance to a group. Next week, a new table is created in main.finance. Can the group (which already has USE CATALOG and USE SCHEMA) query the new table? | governance / B4 | outline-alignment-candidate | False |
| governance #5 | s_9d4bcd5cf6b5ee3e | The email column of a customers table must appear masked (for example '***') for everyone except members of the pii_readers group, without creating a separate view. Which Unity Catalog feature fits? | security-compliance / B4 | outline-alignment-candidate | False |
| governance #6 | s_763d674b97b2e18b | A data engineer wants to know which downstream tables and dashboards will be affected if a column in silver.orders is renamed. Which Unity Catalog capability helps most? | governance / B4 | foundation-only | False |
| governance #7 | s_5b7bd7a425b30998 | An external table in Unity Catalog points to a cloud storage location. A user with sufficient privileges runs DROP TABLE on it. What happens? | security-compliance / B4 | foundation-only | False |
| governance #8 | s_8a4185885474b419 | In Unity Catalog, which object combines a storage credential with a specific cloud storage path so that access to that path can be governed with privileges? | security-compliance / B4 | foundation-only | False |
| governance #9 | s_2fbce6fec92b3935 | A team needs to store and govern non-tabular files (images, PDFs and raw CSV drops) with Unity Catalog permissions and access them at paths like /Volumes/main/raw/landing/. Which object should they create? | security-compliance / B4 | foundation-only | False |
| governance #10 | s_3034a7e956fab8b5 | A company must share a live, read-only Delta table with a partner that does NOT use Databricks, without copying data to the partner's systems. What should they use? | ingestion / B2 | outline-alignment-candidate | False |
| governance #11 | s_3690d372dbcda76d | An auditor asks which users read a sensitive table during the last 30 days. Where can a Unity Catalog administrator query this information? | monitoring / B5 | outline-alignment-candidate | False |
| governance #12 | s_b569f7e6b0273406 | A Delta table must reject any write in which quantity is negative, so that invalid data never lands in the table. Which approach enforces this at the table level? | manipulation / B3 | foundation-only | False |
| governance #13 | s_9fe1b226f514e7b6 | Which of the following are securable objects on which privileges can be granted in Unity Catalog? (Choose all that apply.) | security-compliance / B4 | foundation-only | False |
| governance #14 | s_6e832e5dc0595960 | A group is granted SELECT on the schema main.sales. A new table main.sales.returns is created afterwards. Can the group query it? | governance / B4 | outline-alignment-candidate | True |
| governance #15 | s_e620c1965e7d3b1c | Why should privileges in Unity Catalog usually be granted to groups instead of individual users? | security-compliance / B4 | foundation-only | False |
| governance #16 | s_c1c2e1e1b3f3aa10 | The owner of table main.hr.salaries leaves the company and the account is removed. What is the recommended practice to avoid this problem? | security-compliance / B4 | outline-alignment-candidate | False |
| governance #17 | s_75c3f4f5788b858e | Which privilege is required to let a user create an external table at s3://bucket/landing, given an existing external location that covers that path? | security-compliance / B4 | outline-alignment-candidate | False |
| governance #18 | s_9db018efee3e040f | Which object stores the cloud identity (for example an IAM role) that Unity Catalog uses to access a storage path? | security-compliance / B4 | foundation-only | False |
| governance #19 | s_6cbd6e5276faf541 | A compliance team wants every query on a customers table to return only rows for the user's own region without changing the queries. Which feature fits best? | security-compliance / B4 | outline-alignment-candidate | False |
| governance #20 | s_67c209429093dd6a | A data engineer must find which columns of downstream tables are derived from the column raw.crm.customers.email. Which Unity Catalog capability helps? | governance / B4 | foundation-only | True |
| governance #21 | s_b3add92779f3c098 | Which Delta table constraint is actually enforced on write in Databricks? | manipulation / B3 | foundation-only | True |
| governance #22 | s_007c346cf4d13470 | Which actions help restrict who can see personal data (PII) in a Unity Catalog table? (Choose all that apply.) | security-compliance / B4 | outline-alignment-candidate | False |
| governance #23 | s_4382bf5fa34c5c1b | A security analyst needs a queryable audit trail of who accessed which tables. Where should they look? | monitoring / B5 | outline-alignment-candidate | True |
| governance #24 | s_e0385eed11dfd4db | Dropping a managed table in Unity Catalog by mistake: which statement is correct shortly afterwards? | security-compliance / B4 | foundation-only | False |
| ingestion #1 | s_d85e07bed6582566 | Millions of small JSON files land continuously in a cloud storage path. The team needs scalable, incremental ingestion into a Delta table that processes each file exactly once and can infer and evolve the schema. Which approach is most appropriate? | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #2 | s_0ea0d93078146e53 | A data engineer runs the same COPY INTO command twice against the same source directory, and no new files have arrived between runs. What happens on the second run? | ingestion / B2 | foundation-only | False |
| ingestion #3 | s_a748e76a0a93f1d6 | Which Auto Loader option tells Auto Loader where to store the inferred schema so that it can track schema changes across stream restarts? | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #4 | s_f13537bb1b0c8f3a | An Auto Loader stream was started without a user-provided schema (default schema evolution mode). A new column appears in incoming files. What is the expected behavior? | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #5 | s_ed6f868442d5fe1b | Auto Loader ingests JSON using schema inference with cloudFiles.inferColumnTypes = true, and the column amount was inferred as DOUBLE. Later, some records contain amount = "N/A". With default settings, where does Auto Loader keep that value? | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #6 | s_e3f3a90b94f41c30 | Auto Loader infers the schema of CSV files, and every column comes out as STRING. What change makes Auto Loader infer numeric and date types? | ingestion / B2 | foundation-only | False |
| ingestion #7 | s_bd0ae0a8f0d09c14 | A streaming ingestion job should run once per hour from a scheduled job, process all data that has arrived since the last run (possibly in several micro-batches), and then stop so the compute can shut down. Which trigger should be used? | code-processing / B3 | outline-alignment-candidate | False |
| ingestion #8 | s_020c97691cc0fa4b | What is the purpose of the checkpointLocation option when writing a Structured Streaming query to a Delta table? | code-processing / B3 | foundation-only | False |
| ingestion #9 | s_797e45f8d1df1305 | An Auto Loader stream monitors a very large directory receiving a high volume of new files, and directory listing has become slow and costly. Which Auto Loader configuration addresses this? | optimization / B5 | outline-alignment-candidate | False |
| ingestion #10 | s_7765df8ce82c4094 | Fill in the blank to read files with Auto Loader in Python: spark.readStream.format("___").option("cloudFiles.format", "json") | ingestion / B2 | foundation-only | False |
| ingestion #11 | s_63ea50df09e244de | New CSV files sometimes contain extra columns. A data engineer loads them with COPY INTO and wants the target Delta table schema to evolve to include the new columns. Which option should be added? | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #12 | s_0f018c3d465f3961 | What does the following SQL do? SELECT * FROM read_files('/Volumes/main/raw/landing/orders/', format => 'csv', header => true) | ingestion / B2 | foundation-only | False |
| ingestion #13 | s_9c10c691b6adf09b | Which of the following ingest new files INCREMENTALLY, without reprocessing files that were already loaded? (Choose all that apply.) | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #14 | s_6e7739d02207cfeb | A notebook run as a job task must receive a run_date parameter. Inside the notebook, how is the parameter value typically read? | code-processing / B3 | outline-alignment-candidate | False |
| ingestion #15 | s_fc6c718c626270af | An Auto Loader job must process all files currently in the landing folder, then stop so the cluster can shut down, while still remembering which files were processed. Which trigger should be used? | code-processing / B3 | outline-alignment-candidate | True |
| ingestion #16 | s_6b78319d7218c676 | Auto Loader reads JSON and a new field appears in incoming files. The team wants the stream to keep running with the existing schema and capture the new field without failing. Which schema evolution mode fits? | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #17 | s_0dcb0fa3200b6b86 | What does COPY INTO do when it is run again on a folder where some files were already loaded? | ingestion / B2 | foundation-only | True |
| ingestion #18 | s_8b08944c7bc0cea1 | A SQL-only team wants incremental ingestion of new JSON files from a volume into a managed table, refreshed on a schedule, with minimal code. Which is the best fit? | code-processing / B3 | outline-alignment-candidate | False |
| ingestion #19 | s_494ffb69c2e59cca | In a Lakeflow Declarative Pipeline, which code produces a streaming table? | code-processing / B3 | outline-alignment-candidate | False |
| ingestion #20 | s_aec86e77604a1210 | A pipeline expectation should keep invalid rows out of the target table but let the update continue. Which clause is needed? | manipulation / B3 | outline-alignment-candidate | False |
| ingestion #21 | s_305ece43895fbe17 | A CDC feed can deliver changes out of order. Which setting in a pipeline's AUTO CDC / APPLY CHANGES flow lets it apply the correct latest change per key? | code-processing / B3 | outline-alignment-candidate | False |
| ingestion #22 | s_c70afc5f6ade7c5d | After fixing a bug in the transformation logic of a streaming table in a pipeline, the team wants to reprocess all source data into it from scratch. What should they run? | debug-deploy / B6 | outline-alignment-candidate | False |
| ingestion #23 | s_c457f730a968bbc8 | Which are reasons to prefer Auto Loader over COPY INTO for ingestion? (Choose all that apply.) | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #24 | s_5e8bbda1cbf63647 | Which Auto Loader option makes JSON and CSV columns be inferred as real data types (int, timestamp) instead of STRING? | ingestion / B2 | foundation-only | True |
| ingestion #25 | s_c182902142222488 | An engineer wants to record which source file each bronze row came from. What is the simplest approach when reading with Auto Loader? | ingestion / B2 | outline-alignment-candidate | False |
| ingestion #26 | s_dee1fe795848ac39 | An Auto Loader stream in directory listing mode is slow because the source folder has an enormous number of files. What is a recommended fix? | optimization / B5 | outline-alignment-candidate | True |
| platform #1 | s_d925bf2181c37f0d | A company currently copies data from its data lake into a separate data warehouse for BI, and keeps another copy for ML. Which statement best describes how a data lakehouse addresses this? | data-modeling / B1 | foundation-only | False |
| platform #2 | s_4a8dfb52c1b8ac3f | In a workspace that uses classic (non-serverless) compute, where do the cluster VMs that process customer data run? | code-processing / B3 | foundation-only | False |
| platform #3 | s_ffc6ae757714fdfe | A nightly production notebook is scheduled as a job but runs on a long-lived all-purpose cluster that the team also uses interactively. The team wants to reduce cost and avoid interference. What should they do? | optimization / B5 | outline-alignment-candidate | False |
| platform #4 | s_15eda658c3b5a020 | What is Photon? | optimization / B5 | foundation-only | False |
| platform #5 | s_a6256b21aba14927 | Business analysts need to run ad-hoc SQL queries and power BI dashboards on Delta tables. Which compute resource is designed for this? | optimization / B5 | foundation-only | False |
| platform #6 | s_9134368e42b413d8 | A team wants interactive notebooks and jobs to start in seconds without configuring cluster sizes, instance types or Databricks Runtime versions. Which option meets this need? | code-processing / B3 | outline-alignment-candidate | False |
| platform #7 | s_652a65b91ce329ac | How is a Delta Lake table physically stored? | data-modeling / B1 | foundation-only | False |
| platform #8 | s_e1e852bb3866e69e | A data engineer wants to version-control notebooks in GitHub, create a feature branch, commit and pull changes directly from the Databricks workspace. Which feature should they use? | debug-deploy / B6 | foundation-only | False |
| platform #9 | s_e75413d33b8d16ef | Which of the following are capabilities of Delta Lake? (Choose all that apply.) | data-modeling / B1 | foundation-only | False |
| platform #10 | s_84ce5ae67baf96a9 | Several analysts must share one cluster, and Unity Catalog permissions must be enforced per user with user isolation. Which access mode should the cluster use? | security-compliance / B4 | outline-alignment-candidate | False |
| platform #11 | s_be388089a05376e1 | In the medallion architecture, which layer should hold raw data ingested from source systems with minimal transformation, preserving history for reprocessing? | data-modeling / B1 | foundation-only | False |
| platform #12 | s_e1b8c05f97ab631d | A team does not want to schedule OPTIMIZE and VACUUM manually for their Unity Catalog managed tables. Which feature can run these maintenance operations automatically? | optimization / B5 | outline-alignment-candidate | False |
| platform #13 | s_e8e00a656ca9e06d | A data engineer wants a single governance model (permissions, lineage, audit) shared by several Databricks workspaces in the same cloud region. What provides this? | governance / B4 | foundation-only | False |
| platform #14 | s_201e0bf6a15ad929 | A job on a classic multi-node cluster calls collect() on a 200 GB DataFrame and fails with an out-of-memory error. Which component ran out of memory? | debug-deploy / B6 | outline-alignment-candidate | False |
| platform #15 | s_29f8991730c1b9d0 | In a notebook whose default language is Python, how can one cell be run as SQL? | code-processing / B3 | foundation-only | False |
| platform #16 | s_c8a62eb0925128a8 | A team stores raw PDF files and wants them governed by Unity Catalog permissions and accessible on any UC-enabled compute with a path like /Volumes/... Which should they use? | security-compliance / B4 | foundation-only | True |
| platform #17 | s_57b43ae264c6627a | Which statement about Delta UniForm is correct? | data-modeling / B1 | foundation-only | False |
| platform #18 | s_e587992770d581c6 | A manager asks how to see which jobs consumed the most DBUs last month, across the account. Where can the data engineer query this? | monitoring / B5 | outline-alignment-candidate | False |
| platform #19 | s_ca6a77d6a6182fb1 | Which are benefits of serverless compute for jobs and notebooks? (Choose all that apply.) | code-processing / B3 | foundation-only | False |
| platform #20 | s_e2b8345f39781320 | Which Databricks workload type is MOST appropriate for BI tools connecting over JDBC/ODBC to run SQL on lakehouse tables? | optimization / B5 | foundation-only | True |
| platform #21 | s_bef5a7a95442b4e1 | A Databricks notebook writes a temporary file with open('/tmp/out.csv','w') in Python and then a Spark job running on workers tries to read it as file:/tmp/out.csv. What is the likely result? | code-processing / B3 | outline-alignment-candidate | False |
| platform #22 | s_b534a2b2110efdf8 | A company wants the lowest-maintenance way to keep Unity Catalog managed tables compacted and vacuumed. Which option fits? | optimization / B5 | outline-alignment-candidate | True |
| platform #23 | s_7c621b60d4ef91a3 | What is the main difference between open sharing and Databricks-to-Databricks Delta Sharing? | ingestion / B2 | outline-alignment-candidate | False |
| processing #1 | s_22b66dca9d5d2352 | A data engineer upserts customer updates into a Delta table:  MERGE INTO customers t USING updates s ON t.customer_id = s.customer_id WHEN MATCHED THEN UPDATE SET * ___  Which clause must replace ___ so that customers that do not yet exist are added?  | manipulation / B3 | foundation-only | False |
| processing #2 | s_4c30ac5b180000ba | A MERGE INTO statement fails with an error saying that multiple source rows matched and attempted to modify the same target row. What is the correct fix? | manipulation / B3 | outline-alignment-candidate | False |
| processing #3 | s_3c56a7d0578fc060 | A Delta table must be fully replaced by the results of a new query that also changes some column data types. The table history must be preserved. Which statement should be used? | data-modeling / B1 | foundation-only | False |
| processing #4 | s_6db43a7e6e0352ab | Which query returns the contents of the Delta table orders as it was at version 5? | data-modeling / B1 | foundation-only | False |
| processing #5 | s_d0c1e3242a353a63 | A faulty job deleted most rows from a Delta table 2 hours ago (version 42). The table was at version 41 before the bad job. VACUUM has not been run since. What is the simplest way to roll the table back? | debug-deploy / B6 | outline-alignment-candidate | False |
| processing #6 | s_d2975188bd2fdc0b | A Delta table uses the default retention settings. A user runs VACUUM on it today. Tomorrow, an analyst tries to time travel to a version from 10 days ago. What is the most likely outcome? | optimization / B5 | foundation-only | False |
| processing #7 | s_4824e58e1d24e00f | Queries on a large Delta table usually filter on customer_id, a column with millions of distinct values. The access pattern may change in the future. Which approach is recommended to improve data skipping? | optimization / B5 | outline-alignment-candidate | False |
| processing #8 | s_1948f0990aca2440 | A table has a column items of type ARRAY<STRUCT<sku: STRING, qty: INT>>. The engineer needs one output row per element of items. Which function should be used? | manipulation / B3 | foundation-only | False |
| processing #9 | s_30427c6ff13e8f5d | A bronze table has a STRING column payload containing JSON documents. The engineer wants to turn it into a STRUCT column with typed fields. Which function is designed for this? | manipulation / B3 | foundation-only | False |
| processing #10 | s_cca105a8fac51de2 | Given a column items of type ARRAY<STRUCT<sku: STRING, qty: INT>>, which expression keeps only the elements with qty greater than 0, without exploding the array? | manipulation / B3 | outline-alignment-candidate | False |
| processing #11 | s_175c57d7f743bab3 | A table has rows (store, month, revenue). A report needs one row per store with a separate column for each month's revenue. Which SQL feature is designed for this reshaping? | manipulation / B3 | outline-alignment-candidate | False |
| processing #12 | s_e02e6b597ea93cf1 | A data engineer needs to find who ran the last MERGE on a Delta table, when, and how many rows it updated. Which command provides this? | monitoring / B5 | foundation-only | False |
| processing #13 | s_de5be555c931eb25 | Change Data Feed is enabled on a Delta table. Which values can appear in the _change_type column when reading the change feed? (Choose all that apply.) | optimization / B5 | foundation-only | False |
| processing #14 | s_ed02d9bce28d543b | In PySpark, which statement saves a DataFrame df as a Unity Catalog managed table main.sales.orders, replacing existing data? | data-modeling / B1 | foundation-only | False |
| processing #15 | s_1e1afeae15d1bd6f | A data engineer runs CREATE TEMPORARY VIEW recent_orders AS SELECT ... in a notebook. A colleague attached to the same cluster in a different notebook tries to query recent_orders. What happens? | code-processing / B3 | outline-alignment-candidate | False |
| processing #16 | s_f1d225665f5068f9 | Which query returns only the orders that have NO matching customer in the customers table? | manipulation / B3 | outline-alignment-candidate | False |
| processing #17 | s_001f4624fb479efc | A table events(id, updated_at, ...) has several rows per id. Which query keeps only the latest row per id? | manipulation / B3 | outline-alignment-candidate | False |
| processing #18 | s_c46a615def2ac957 | Given the ranks of scores 100, 100, 90, which function returns 1, 1, 2? | manipulation / B3 | foundation-only | False |
| processing #19 | s_9362d57d0c1991b2 | A column prices is ARRAY<DOUBLE>. Which expression produces an array with every price increased by 10% without exploding rows? | manipulation / B3 | outline-alignment-candidate | False |
| processing #20 | s_68aaf44c0f957c1f | A streaming aggregation counts events per 5-minute event-time window. Late events must be accepted for up to 10 minutes and old state should be dropped afterwards. What is required? | code-processing / B3 | outline-alignment-candidate | False |
| processing #21 | s_a52590e29518772a | A foreachBatch function MERGEs each micro-batch into a Delta table. Why should this logic be idempotent? | code-processing / B3 | outline-alignment-candidate | False |
| processing #22 | s_6eff93b8c6d0cbe6 | Which join hint avoids shuffling a large fact table when the dimension table is small? | optimization / B5 | outline-alignment-candidate | False |
| processing #23 | s_7c6c7c70593c17a5 | Which of these are wide transformations that usually trigger a shuffle? (Choose all that apply.) | optimization / B5 | outline-alignment-candidate | False |
| processing #24 | s_0b45921b6eb742a6 | Which statement describes the silver layer of the medallion architecture? | data-modeling / B1 | foundation-only | False |
| processing #25 | s_db71163306b37333 | A stream reads a Delta source table. An upstream job runs UPDATE on that source and the stream fails. What is an appropriate approach? | code-processing / B3 | outline-alignment-candidate | False |
| processing #26 | s_1517138484ac3aeb | In PySpark, which expression adds a column total equal to qty times price? | manipulation / B3 | foundation-only | False |
| processing #27 | s_cb2574af9baa11be | A table has a column tags of type ARRAY<STRING>. Which query returns one row per tag? | manipulation / B3 | foundation-only | True |
| productionizing #1 | s_99bcaa0011ff194f | In a Lakeflow Declarative Pipeline (formerly Delta Live Tables), the first dataset ingests append-only JSON files from cloud storage with Auto Loader, and each input record should be processed only once. Which dataset type is most appropriate? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #2 | s_517d05b1c5c4d1c5 | A pipeline defines:  CONSTRAINT valid_amount EXPECT (amount > 0) ON VIOLATION DROP ROW  What happens to records where amount <= 0?  | manipulation / B3 | foundation-only | True |
| productionizing #3 | s_929ab7476196ae46 | A pipeline expectation is declared as CONSTRAINT valid_id EXPECT (id IS NOT NULL) with no ON VIOLATION clause. What is the behavior for rows with a NULL id? | manipulation / B3 | outline-alignment-candidate | False |
| productionizing #4 | s_b5bcf33fb0f65551 | A team requires that a pipeline update stop immediately if any record has a NULL order_id, so bad data never reaches the target. Which expectation clause enforces this? | manipulation / B3 | outline-alignment-candidate | False |
| productionizing #5 | s_cbc3581e7995ecf8 | While iterating on a new pipeline, a data engineer wants to avoid waiting for compute to restart between updates and does not want failed updates to be retried automatically. Which setting fits? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #6 | s_f28d82904462dbf3 | Source data for a pipeline arrives once per day, and a few hours of latency is acceptable. The team wants to minimize compute cost. How should the pipeline run? | optimization / B5 | outline-alignment-candidate | False |
| productionizing #7 | s_f2e5add1a59ec3f3 | A pipeline receives a CDC feed (inserts, updates, deletes) for customers. Events can arrive out of order, and the target must keep full history of each customer as SCD Type 2. What is the recommended approach? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #8 | s_55626232457ead50 | A job has three tasks: ingest_orders, ingest_customers and build_report. build_report must start only after both ingest tasks succeed, and the two ingest tasks should run in parallel. How should the job be configured? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #9 | s_4b6f9afeaf4d5194 | A 6-task job run failed at task 5 because of a transient error; tasks 1–4 succeeded. What is the most efficient way to complete the run? | debug-deploy / B6 | outline-alignment-candidate | False |
| productionizing #10 | s_e1d763f4d92e768c | Task A in a job computes the number of rows ingested, and task B must decide whether to continue based on that number. How can task A pass this small value to task B? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #11 | s_068d815604f2d8af | A job should start automatically whenever new files land in a specific external location or volume, instead of on a fixed schedule. Which trigger type should be used? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #12 | s_b70c6adff8597d96 | A team wants to define jobs and pipelines as code in a Git repository, then deploy the same definitions to dev, staging and production workspaces through CI/CD using the Databricks CLI. Which feature is designed for this? | debug-deploy / B6 | outline-alignment-candidate | False |
| productionizing #13 | s_9fa93943481cf939 | Which of the following can be configured natively for tasks or jobs in Lakeflow Jobs? (Choose all that apply.) | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #14 | s_9fbfa9572e0bd637 | A cleanup task must run after a job's processing tasks whether they succeeded or failed. Which setting achieves this? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #15 | s_c15bc129b2a70647 | A job is scheduled hourly but one run sometimes takes 90 minutes. With default settings (max concurrent runs = 1), what happens to the next scheduled run while the long run is active? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #16 | s_03b1e7980b4d2885 | Task ingest computes a row count and task validate must use it within the same run. How should the value be passed? | code-processing / B3 | outline-alignment-candidate | True |
| productionizing #17 | s_3cd4f83824afb82d | Which command validates a Databricks Asset Bundle configuration without deploying anything? | debug-deploy / B6 | foundation-only | False |
| productionizing #18 | s_f18f3460f3c4d7af | In databricks.yml, how are different environments such as dev and prod defined? | debug-deploy / B6 | outline-alignment-candidate | False |
| productionizing #19 | s_d96270a5ba442c88 | Why is a service principal recommended as the run-as identity for production jobs? | security-compliance / B4 | outline-alignment-candidate | False |
| productionizing #20 | s_bf3d0f9c61d46d0a | A team wants a job to start when new files arrive in a Unity Catalog volume, without polling code. Which feature fits? | code-processing / B3 | outline-alignment-candidate | True |
| productionizing #21 | s_58e6cf907d4cff13 | Which practices fit a production CI/CD flow with Databricks Asset Bundles? (Choose all that apply.) | debug-deploy / B6 | outline-alignment-candidate | False |
| productionizing #22 | s_94e40bd1df16476e | A notebook A defines helper functions. Another notebook needs to use those functions directly in its own session. Which command is appropriate? | code-processing / B3 | foundation-only | False |
| productionizing #23 | s_2be074824d3814f6 | A transient network error makes a task fail occasionally, and a rerun usually succeeds. What is the best configuration to reduce manual work? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #24 | s_d8212bd58fc570f4 | Which setup is typically cheapest and cleanest for a nightly production job on classic compute? | optimization / B5 | outline-alignment-candidate | True |
| productionizing #25 | s_18f1ce87070f671f | A team deploys a bundle to a target configured with mode: development. Which behavior should they expect? | debug-deploy / B6 | outline-alignment-candidate | False |
| productionizing #26 | s_6f85c8465ba4186f | Which requirement applies to a bundle target that uses mode: production? | debug-deploy / B6 | outline-alignment-candidate | False |
| productionizing #27 | s_bb03b325d5a60360 | Which Databricks CLI command deploys a bundle to the target named prod? | debug-deploy / B6 | foundation-only | False |
| productionizing #28 | s_47dc3b80ce4b9957 | In a CI/CD pipeline (for example GitHub Actions), which approach is recommended to authenticate the Databricks CLI for automated production deployments? | debug-deploy / B6 | outline-alignment-candidate | False |
| productionizing #29 | s_b0636e061530c23a | A team wants to run unit tests for their PySpark transformation functions in a CI pipeline before deploying a bundle. Which practice is most appropriate? | code-processing / B3 | outline-alignment-candidate | False |
| productionizing #30 | s_e36411c1bc34dfb0 | In databricks.yml, how can the same bundle use a different value (for example a catalog name) in dev and prod targets? | debug-deploy / B6 | outline-alignment-candidate | False |
| productionizing #31 | s_9a8021ba5f1bad75 | Which statements about Databricks Git folders in a CI/CD workflow are correct? (Choose all that apply.) | debug-deploy / B6 | outline-alignment-candidate | False |
