# 29 thẻ ingestion/pipelines — review chưa áp dụng

Giữ nguyên front/back/example/tags/ID nguồn; nhận xét không phải nghiệm thu.

| # | Front | ID | Nhận xét |
|---|---|---|---|
| 1 | Cú pháp Auto Loader cơ bản trong PySpark | `s_b5099562b233dd83` | Giữ cloudFiles/readStream/Delta sink; ví dụ cần catalog/schema/volume/quyền và checkpoint/schema durable riêng. Chưa chạy Auto Loader. |
| 2 | cloudFiles.schemaLocation vs checkpointLocation | `s_ede4df4e709fc2e2` | Giữ phân biệt schema và tiến độ. Không biến việc cùng thư mục thành yêu cầu bắt buộc; ghi lifecycle và quyền từng query. |
| 3 | cloudFiles.inferColumnTypes | `s_acd60590ecdff168` | Giữ inferColumnTypes nhưng inference là sampled, không xác nhận mọi record; thêm kiểm schema, type mismatch và dữ liệu rescue. |
| 4 | cloudFiles.schemaHints | `s_da694a8ab8398b1f` | schemaHints hướng dẫn reader, không bảo đảm cast hay business validity; mismatch cần rescue/quarantine theo format. |
| 5 | cloudFiles.schemaEvolutionMode | `s_ba94eab133a0f6bc` | addNewColumns mặc định khi không supplied schema là đúng scope; none không luôn mất field nếu rescuedDataColumn đang bật. Sink evolution là bước khác. |
| 6 | cloudFiles.maxFilesPerTrigger và maxBytesPerTrigger | `s_20d76e189d8471e4` | Giữ giới hạn micro-batch và byte soft-limit; không cam kết giới hạn bộ nhớ tuyệt đối hoặc event-time latency. |
| 7 | Auto Loader backfill | `s_32a02bb1dd4fa830` | Sửa phạm vi classic notification: managed file events tự backfill, không dùng backfillInterval cùng useManagedFileEvents. Listing có thể có chiến lược/version khác, không khẳng định luôn full listing. |
| 8 | Auto Loader với Trigger.AvailableNow | `s_a87f5bf96c1c6d68` | AvailableNow có ranh giới dữ liệu cho lần trigger và checkpoint lifecycle; không exactly-once mọi side effect hay luôn tiết kiệm trên mọi workload. |
| 9 | cloudFiles.useNotifications | `s_433fe884136c11df` | useNotifications là classic; thêm managed file events, external location và runtime support. Tài nguyên SNS/SQS ở AWS khác các cloud khác. |
| 10 | Thêm cột metadata file khi đọc (_metadata) | `s_556af9adea36d311` | Ví dụ multiline thiếu ngoặc nối biểu thức: AST hiện lỗi IndentationError, bọc ngoặc parse được. Chọn metadata fields tường minh tránh schema drift; chưa chạy Auto Loader. |
| 11 | COPY INTO — tính idempotent và nguồn | `s_2efbcd59c58dd827` | File-load idempotency không business dedup; không có cutoff nghìn/triệu tuyệt đối. Cần target/load-state và source identity không đổi. |
| 12 | COPY INTO với FORCE | `s_b07adf00d168ca0a` | Giữ force có thể reprocess/trùng; dùng fixture riêng, không trình bày như biện pháp retry mặc định. |
| 13 | COPY INTO — FORMAT_OPTIONS và transform khi nạp | `s_b69581bb932b7600` | CAST lúc nạp có thể fail trước kiểm chất lượng; cần header/schema và quarantine/try_cast theo policy. SQL chưa chạy trên DBR. |
| 14 | read_files (table-valued function) | `s_b9712a8164c3178a` | Giữ read_files TVF; format/support/runtime và UC quyền là tiền đề. Batch ad hoc khác streaming consumption semantics. |
| 15 | CREATE STREAMING TABLE ... AS SELECT | `s_6da8f11c0b513abe` | Streaming append source hợp mục tiêu; source updates/deletes không tự thành CDC. Refresh/full refresh và retention cần dạy riêng. |
| 16 | Materialized view | `s_b12cd319ecf5884f` | Giữ MV aggregate; incremental là lựa chọn engine theo query/cost/compute hỗ trợ, không bảo đảm mọi refresh chỉ đọc dữ liệu mới. |
| 17 | Khai báo dataset trong pipeline bằng Python | `s_492cb591998ae75a` | Khuyến nghị decorator rõ table cho streaming, materialized_view cho batch; legacy table/batch behavior cần scope. Dataset function không collect/write/external side effects. |
| 18 | Cú pháp tham chiếu dataset trong pipeline | `s_356e977a975e618b` | DAG từ references đúng; dependencies phải tồn tại và catalog/schema được resolve đúng. Không gọi function tự chạy để materialize. |
| 19 | Expectation EXPECT (warn) | `s_77f9089309931d42` | Warn giữ dòng vi phạm, metric có giới hạn operator/flow/run. Predicate nullable cần policy explicit; không đồng nhất với Delta CHECK. |
| 20 | Expectation ON VIOLATION DROP ROW | `s_18f5d02c3e08c6e1` | Drop loại dòng sai nhưng không tạo quarantine tự động; lưu input/reason để điều tra và đặt ngưỡng mất dữ liệu. Chưa kiểm native Lakeflow metrics. |
| 21 | Expectation ON VIOLATION FAIL UPDATE | `s_97c2ee3465299716` | Sửa dừng cả update/rollback thành phạm vi failed flow/table transaction; triggered parallel flows có thể hoàn tất. Không hứa rollback toàn DAG hay side effects. |
| 22 | Expectations trong Python | `s_795418152f5f1679` | Giữ các decorator expectations là Lakeflow extension; ví dụ batch nên dùng materialized_view rõ ý. Import module OSS không bảo đảm có expect; không gọi runtime đã kiểm. |
| 23 | Event log của pipeline | `s_4c78d970904d8fa6` | Event log cho metrics/state/lineage; fail không ghi metric như warn/drop, standalone SQL object không có Data quality tab. Query cần quyền/support. |
| 24 | AUTO CDC INTO (APPLY CHANGES) — tham số chính | `s_3e9858ba96787152` | SEQUENCE BY phải phản ánh thứ tự nguồn đáng tin, tie dùng STRUCT/tie policy; target streaming và CDC edition/runtime prerequisites. Chưa chạy AUTO CDC. |
| 25 | SCD Type 1 vs Type 2 trong pipeline | `s_30229f63c30e1774` | Giữ SCD1/2 nhưng phân biệt source effective order với wall-clock ingest và history tracking columns. Không dùng bài này thay toàn bộ nền tảng SCD data-eng. |
| 26 | Pipeline target và mô hình publish | `s_9aa261d91d7c333e` | Sửa mọi dataset publish: PRIVATE tables không publish metastore. Default catalog/schema không đồng nghĩa mọi tên multi-part đều bị ép cùng đích. |
| 27 | Pipeline update: full refresh vs refresh thường | `s_d0490a2328cfb76c` | Phân biệt MV refresh có thể recompute, ST chỉ phần mới; full refresh chỉ tái tạo phần nguồn còn retention. Reset checkpoints riêng không xóa target nên có rủi ro replay/trùng. |
| 28 | Pipeline compute: serverless và chế độ | `s_207e46ec0f8d56c2` | Giữ triggered/continuous và serverless/classic scope; không cam kết triggered luôn rẻ hơn. UI/API/Jobs trigger còn có retry/restart behavior khác. |
| 29 | Khi nào dùng Auto Loader thay vì COPY INTO? | `s_2dae2ea0e9659491` | Giữ so sánh theo nhu cầu, tránh cutoff file cứng hoặc cho rằng COPY INTO không schema evolution. SQL streaming read_files cần support/permissions. |
