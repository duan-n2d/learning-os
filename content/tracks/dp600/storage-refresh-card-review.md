# Review 52 thẻ Delta và performance — chưa sửa nguồn

Mỗi dòng gắn số thứ tự và front nguyên văn. Nhận xét là hướng sửa pending, không phải xác nhận back đã sửa. Các thuộc tính product chưa có Fabric runtime được ghi điều kiện; lab Delta/M được dẫn trong [báo cáo chính](storage-refresh-review.md).

## dp600-lakehouse-delta — 26 thẻ

| # | Front | Nhận xét |
|---|---|---|
| 1 | Một lakehouse Fabric tự tạo ra những thành phần nào? | Mốc ngừng tự tạo default semantic model 05/09/2025 khớp docs hiện hành. Giữ; phân biệt endpoint tự tạo với model người dùng tạo riêng. |
| 2 | Định dạng bảng mặc định của lakehouse Fabric? | Delta là ý chính đúng. Bổ sung điều kiện table discovery/shortcut và schema tương thích; file Parquet thuần không có Delta log không tự thành Delta table. |
| 3 | Delta Lake đem lại những gì so với Parquet thuần? | Giữ chức năng, thêm transaction từng bảng; retention/runtime/schema rules giới hạn time travel/evolution. Không suy ra transaction nhiều bảng. |
| 4 | SQL analytics endpoint của lakehouse cho phép gì? | Giữ đọc Delta bằng T-SQL và DDL được hỗ trợ; không coi toàn bộ SQL Server surface đều có. Security áp theo đường truy cập, không bảo vệ tự động Spark/OneLake. |
| 5 | Metadata sync của SQL analytics endpoint | Giữ async sync/manual refresh, bỏ cam kết độ trễ ngắn như SLA. Phải kiểm metadata thấy cột mới trước khi chạy semantic model. |
| 6 | Medallion architecture | Bronze append là mẫu thiết kế, không luật bắt buộc; retention/source mutability quyết định rebuild. Tái dùng review medallion, không tạo bài lặp. |
| 7 | Lakehouse schemas là gì? | Giữ nhóm schema; cross-workspace cần đúng shortcut type, namespace và quyền. Không đồng nhất schema.table trong SQL với mọi Spark/ABFS path. |
| 8 | OPTIMIZE trong Delta | Lab compaction 12→1 giữ 12 dòng/tổng 78. VORDER là Fabric capability riêng chưa test; không hứa mọi OPTIMIZE làm query nhanh hơn. |
| 9 | VACUUM trong Delta | Sai factual ở không còn snapshot nào tham chiếu. File không còn trong current state nhưng historical version có thể cần; lab đã tái hiện mất historical read sau vacuum fixture. Giữ retention an toàn, không khuyến nghị 0 giờ. |
| 10 | Time travel trong Delta | Giữ phụ thuộc log và data files còn đủ; chỉ có log/version number không bảo đảm đọc được sau retention cleanup. |
| 11 | V-Order là gì? | Tương thích Parquet đúng; tốc độ/write overhead phụ thuộc workload. Chưa benchmark Fabric, không ghi nhanh hơn như bảo đảm. |
| 12 | Bảng đã V-Order có đọc được bằng engine ngoài Fabric không? | Giữ compatibility định dạng; engine vẫn phải hỗ trợ các Delta/Parquet features của bảng. Không có test file V-Order thực trong lô này. |
| 13 | Table maintenance trong lakehouse UI | Mô tả UI hợp lý; cần ghi quyền, runtime và ảnh UI hiện hành khi thực hành. Không coi native Delta lab là click UI Fabric. |
| 14 | Lệnh upsert bảng Delta bằng PySpark | Snippet thiếu source dedup/version condition; matched update all có thể ghi đè newer bằng late event. Chuẩn bị fixture duplicate key/update/delete trước nghiệm thu MERGE thật. |
| 15 | Managed table vs External table trong lakehouse | Phân biệt external Spark table với OneLake shortcut. Drop metadata/link không mặc nhiên xóa target; phải mô tả engine/catalog và kiểm path trước thao tác. |
| 16 | Cách nạp file CSV từ máy cục bộ vào lakehouse | Giữ các đường nạp; bổ sung schema/type/PII/quarantine và giới hạn UI, không hứa mọi file CSV tự parse đúng. |
| 17 | Partitioning bảng Delta trong Fabric | Mốc khoảng 1 TB là guideline workload, không quy tắc cứng. Kiểm distribution/file size/query pruning, tránh cột quá nhiều giá trị. |
| 18 | Small file problem | Giữ overhead và compaction; thêm active files khác retained historical files, optimize write không tự dọn mọi file cũ. |
| 19 | Optimize write | Giữ ý phân phối trước ghi; cấu hình Spark Microsoft cần đúng runtime. Lab delta-rs không kiểm spark.microsoft.delta.optimizeWrite.enabled. |
| 20 | Lakehouse hỗ trợ Spark SQL, PySpark, Scala, R trong notebook; ngôn ngữ nào cho SQL analytics endpoint? | Đáp án T-SQL giữ; giới hạn DDL đúng support surface, không chuyển ngầm sang DML ghi Delta. |
| 21 | Schema evolution khi ghi Delta bằng PySpark | Giữ mergeSchema/overwriteSchema; bổ sung downstream contract và không coi type change/drop/rename đều được xử lý bằng append mergeSchema. |
| 22 | Change Data Feed (CDF) trong Delta | Giữ row changes; cần enable point, retention và checkpoint; không hứa CDF chứa toàn bộ lịch sử trước khi bật. Chưa chạy CDF trong lô này. |
| 23 | Materialized lake views | Phân biệt lakehouse materialized lake view với SQL non-materialized view và Warehouse feature. Refresh/support/lineage theo tenant/version, không suy ra tất cả biến đổi đều incremental. |
| 24 | Ghi dữ liệu vào Files vs Tables khi nào dùng? | Giữ landing vs managed table; Files cũng có thể chứa dữ liệu có cấu trúc. Tables không tự bảo đảm chất lượng/quyền/semantic model. |
| 25 | Lakehouse có hỗ trợ multi-table transaction không? | Delta từng bảng đúng; lab hai bảng 100/100→150/100→150/150 minh họa separate commits, không proof mọi Fabric transaction feature. Warehouse chỉ khi workload/surface hỗ trợ transaction yêu cầu. |
| 26 | Cách đọc bảng lakehouse từ notebook khác workspace | Giữ ABFS/shortcut; đường dẫn không cấp quyền, phải xác thực effective identity và table schema/path. |

## dp600-performance-monitoring — 26 thẻ

| # | Front | Nhận xét |
|---|---|---|
| 1 | Những nguyên nhân khiến Direct Lake on SQL endpoint fallback DirectQuery | Phải tách RLS/view fallback khỏi CLS/OLS denied-object error. Không dạy fallback là cách bypass denied column. |
| 2 | Guardrails của Direct Lake phụ thuộc gì? | Giữ SKU và mode; phân biệt model-on-disk, per-query table limits và Max Memory không là guardrail. Gắn ngày nguồn khi nêu số. |
| 3 | Khi nào chọn Direct Lake on OneLake thay vì on SQL endpoint? | Giữ multi-source/Import/no fallback; thêm OneLake security và identity. Không SQL RLS không có nghĩa có thể bỏ bảo mật nguồn. |
| 4 | Cách tối ưu bảng Delta cho Direct Lake | Giữ hướng đo file layout; không áp ít file lớn bất kể partition/concurrency. V-Order và kích thước row group cần benchmark thực. |
| 5 | Automatic updates của Direct Lake | Giữ auto reframe khi bật; không là real-time SLA hoặc atomic publish nhiều bảng. ETL publish marker cần thiết kế riêng. |
| 6 | Warming/paging trong Direct Lake | Cold/warm đúng; working-set eviction/refresh/memory pressure có thể làm query lại cold, không chỉ dùng nhiều lần sẽ ở RAM mãi. |
| 7 | Delta table nên kích thước file bao nhiêu? | Mốc MB/GB và 8M row group là guideline theo workload/version; số dòng không suy trực tiếp ra bytes. Cần đo wide/narrow columns. |
| 8 | V-Order có tác dụng thế nào với Direct Lake? | Cần giảm tuyệt đối hóa nạp nhanh/RAM ít. Đo cold/warm, read/write và compression; delta-rs lab không xác minh V-Order. |
| 9 | VACUUM mặc định giữ lại bao lâu? | 168 giờ là mặc định phổ biến theo docs/runtime được kiểm; không hướng dẫn tắt safety như thao tác thường ngày. Retention cần bao phủ reader/history/recovery. |
| 10 | Query plan trong DAX Studio | Giữ logical/physical/Server Timings; nhiều SE query hoặc FE cao chỉ là tín hiệu, phải đối chiếu query/data/cache và correctness. |
| 11 | Formula Engine vs Storage Engine | Mô hình FE/SE nhập môn hợp lý nhưng SE không chỉ VertiPaq khi DirectQuery. Không suy từ single-thread FE ra mọi iterator đều sai. |
| 12 | Performance Analyzer trong Power BI Desktop | Giữ phân rã visual timings; Other không chỉ thời gian server. Chạy lại cùng filter/cache và đo nhiều lượt. |
| 13 | Quy tắc tối ưu DAX cơ bản | Các quy tắc không là rewrite tương đương tự động; filter replacement/intersection và iterator grain phải kiểm trước so latency. |
| 14 | Giảm kích thước model Import | Bỏ cột/cardinality có ích có điều kiện; tính ở nguồn nhưng Import cùng cột không tự giảm RAM. Aggregation thêm bảng có thể tăng RAM nếu vẫn giữ detail Import. |
| 15 | Dùng VertiPaq Analyzer để làm gì? | Giữ thống kê column/model size; dùng số đo trước/sau cho claim RAM, phân biệt compressed storage và query memory. |
| 16 | Query insights trong Warehouse | Giữ view names theo docs; quyền/phạm vi/retention cần kiểm thực tế, không dùng như trace mọi query tenant. |
| 17 | Monitoring hub | Trang tập trung nhưng chỉ hoạt động người dùng có quyền/phạm vi hỗ trợ; không nhìn mọi tenant activity chỉ vì vào hub. |
| 18 | Fabric Capacity Metrics app | Giữ vai trò đo CU/throttling; quyền cài và quyền xem cần tách, kiểm scope không mặc định ai cũng capacity admin. |
| 19 | Throttling trong Fabric | Giữ delay/rejection theo mức carryforward; không coi một spike CPU là chứng minh CU throttling. Cần metrics/time window thực. |
| 20 | Smoothing | 24h/5 phút cần nguồn hiện hành và loại operation; không phải SLA query hoặc bảo đảm hết throttling sau đúng khoảng đó. Chưa chạy capacity thật. |
| 21 | Interactive vs background operations | Phân loại dựa bảng operation/billing chính thức, không chỉ người bấm hay scheduler chạy. Cùng workload có nhiều operation khác loại. |
| 22 | Workspace monitoring | Eventhouse/KQL cần enable/quyền/supported logs/cost; không hứa tự có mọi Spark/model trace cho mọi workspace. |
| 23 | Cách tăng tốc Dataflow Gen2 | Folding/Fast Copy/staging có eligibility và trade-off; thêm baseline bytes/duration/data correctness, không bật mọi tùy chọn cùng lúc rồi suy nguyên nhân. |
| 24 | Spark: cách giảm shuffle và small files | Broadcast theo actual size/memory; AQE/config không chữa skew/giant dimension vô điều kiện. Giữ Spark UI; reuse ingestion fixture cho join correctness. |
| 25 | Aggregations cải thiện hiệu năng thế nào? | Chỉ khi mapping/grain/measure/security match; distinct/average không cộng đơn giản. 11 ca M có ví dụ 3≠2 và 18≠14, không proof engine hit. |
| 26 | Chuyển calculated column sang nguồn (ETL) | Claim giảm kích thước model tự động là sai nếu vẫn Import cùng values/cardinality. Có thể giảm công tính refresh, phải đo riêng; on SQL restrictions dẫn support matrix theo ngày. |
