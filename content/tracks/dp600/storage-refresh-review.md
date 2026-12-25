# Review Direct Lake, refresh và hiệu năng — 2026-12-04

Lần đọc này gồm `direct-lake-fallback` (7 step, 3 check), bốn library `semantic-storage-modes-direct-lake`, `incremental-refresh-aggregations`, `performance-tuning`, `calculation-groups`; 52 thẻ và 24 câu chưa nằm trong hai lô trước. Đây là phát hiện và đề sửa **chưa áp dụng**, không phải nghiệm thu nội dung. Nguồn giảng, stem, ID và taxonomy giữ nguyên.

## Learn: từng bước và check

| Bước | Nhận xét và sửa cần làm khi được duyệt |
|---|---|
| 1 — Import và DirectQuery | Hình so sánh hữu ích nhưng DirectQuery không bảo đảm mọi visual luôn thấy giao dịch vừa commit: còn cache, thời điểm query và độ trễ nguồn. Thêm ví dụ bảng Sales đã commit nhưng visual chưa query lại. Không xếp tốc độ tuyệt đối chỉ từ storage mode. |
| 2 — Framing | Giữ phân biệt metadata với copy toàn bảng. Đổi cam kết vài giây thành mô tả thao tác; giải thích truy vấn dựa lần framing thành công gần nhất. Automatic updates không là SLA tức thời hay transaction liên bảng. |
| 3 — Transcoding | Giữ cold/warm; thêm cột dùng bởi quan hệ và measure, paging/eviction. Cùng một query có thể chậm lại sau áp lực bộ nhớ dù nguồn không đổi. Phải đo cold và warm riêng, không hứa query sau luôn nhanh. |
| 4 — Fallback | Ghi rõ on SQL analytics endpoint. Automatic cho phép fallback khi thích hợp, không bảo đảm query luôn thành công hoặc kết quả luôn đúng với kỳ vọng identity/freshness. DirectLakeOnly chặn fallback để quan sát lỗi; không chữa lỗi nguồn hoặc security. Luồng sơ đồ hiện đã kiểm render; khi viết lại cần mô tả đây là đường thực thi query chứ không phải SQL endpoint đẩy dữ liệu sang một kho khác. |
| 5 — Nguyên nhân | Tách SQL view/RLS gây fallback khỏi truy cập đối tượng/cột bị từ chối gây lỗi. Tách số file, row group, dòng và model-on-disk khỏi Max Memory. Không dùng OPTIMIZE làm đáp án chung cho mọi lỗi. |
| 6 — Guardrails | Ví dụ chẩn đoán: nhiều file nhỏ → compaction rồi đếm lại; vượt số dòng → compaction không giảm dòng; memory paging → đo working set/concurrency. V-Order không mặc nhiên sửa mọi guardrail. Lưu ngày/URL khi dùng số giới hạn SKU. |
| 7 — OneLake | Giữ không fallback; bổ sung effective identity, OneLake security và semantic-model RLS/OLS. Model RLS không bảo vệ đường đọc file trực tiếp. Các trang Microsoft có mô tả khác nhau về SQL RLS ở on OneLake; ghi rõ cần test tenant/mode/identity thay vì hứa luôn thành công hoặc luôn lỗi. |

Ba check có đáp án đúng theo ý chính. Check 1 cần why nói lần framing thành công, không hứa metadata luôn mới nhất trong lúc ETL tiếp tục. Check 2 cần giới hạn non-materialized SQL view, identity có quyền và fallback được cho phép. Check 3 cần why tách guardrail với permission denial; việc không fallback không tự giải quyết security.

## Library: phần đúng, chỗ thiếu và ví dụ cần thêm

### Storage modes và Direct Lake

Giữ bảng bốn storage mode, nhưng bỏ các từ tuyệt đối `nhanh nhất`, `luôn mới`, `mọi connector/đầy đủ tính năng/mọi license`. Phân biệt storage mode của bảng với khả năng composite của cả model. Dual cần dimension có đường DirectQuery phù hợp, không thể tùy tiện đổi mọi bảng Import sang Dual.

Ma trận Direct Lake phải dẫn nguồn theo ngày: on SQL không hỗ trợ composite thông thường; các bảng calculation group/what-if/field parameter là ngoại lệ. Calculated column của on OneLake có giới hạn User Context theo tài liệu hiện hành. Không đóng băng preview hoặc hướng dẫn XMLA cũ như quy tắc vĩnh viễn. Giữ giới hạn MDX user-defined hierarchy, phân biệt bảng Direct Lake với bảng Import trong cùng model.

Ví dụ cần sửa ngay khi được duyệt: semantic-1 Q1 có bảng 2 tỷ dòng trên F64 trong khi bảng giới hạn Microsoft ghi 1.500 triệu dòng/bảng. Đây là mâu thuẫn factual của tình huống, không chỉ câu chữ. Đề thay điều kiện bằng guardrails đã được kiểm thay vì buộc học thuộc số SKU dễ đổi. Max Memory là giới hạn tài nguyên gây paging, không phải guardrail fallback tương đương số dòng.

Tách ba lớp security: effective identity → quyền nguồn → RLS/OLS semantic model. Trang security chuyên biệt nói cột bị CLS/OLS từ chối trả lỗi, RLS/view có thể dùng fallback ở on SQL. Không dạy fallback như cách vượt quyền. [Overview](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview), [storage](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-understand-storage), [security](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-security-integration).

### Incremental refresh, hybrid table và aggregations

Giữ tham số Date/Time và bộ lọc nửa mở. Cần thêm lần refresh đầu thường phải nạp lịch sử theo store period; lần sau refresh một cửa sổ, không chỉ đúng một partition. Late update ngoài cửa sổ, hard delete và đổi partition key phải có quy trình backfill/refresh partition liên quan. Detect data changes không tự thấy mọi hard delete. Không suy từ không có folding rằng mọi connector luôn tải toàn bảng; kiểm query/bytes thực tại nguồn. Hybrid real-time partition có yêu cầu DirectQuery/folding riêng.

Ví dụ M thật: bốn dòng ở ba khoảng nửa mở được chọn đúng bốn lần; dùng cả hai biên đóng được sáu lần. Một order chuyển ngày có thể còn bản cũ 10 ở partition lịch sử và bản mới 12 ở partition mới: hai bản, tổng 22. Đây là mô phỏng dữ liệu partition bằng M, không phải chạy refresh service. [Configure](https://learn.microsoft.com/en-us/power-bi/connect-data/incremental-refresh-configure), [troubleshooting](https://learn.microsoft.com/en-us/power-bi/connect-data/incremental-refresh-troubleshoot).

Câu `Direct Lake không có partition ở tầng model` quá rộng: không dùng chính sách incremental refresh Import không có nghĩa metadata model hoàn toàn không có partition object. Cần giải thích ranh giới Import policy, Direct Lake metadata và Delta partitioning; chưa chạy TOM/XMLA để nghiệm thu cấu trúc thực tế.

Aggregation chỉ hit khi mapping, grain, phép tổng hợp, quan hệ và security phù hợp. Ví dụ literal M: distinct count từng category cộng được 3 trong khi distinct toàn bộ chỉ 2; trung bình hai nhóm bằng 18 nhưng trung bình tất cả dòng bằng 14. Giữ sum/count để tái tổng hợp average đúng trọng số; không cộng tùy tiện DISTINCTCOUNT. Large format không tự cấp quyền XMLA read-write hay tự chọn partition cần refresh.

### Performance tuning

Giữ ba tầng dữ liệu/model/query nhưng chẩn đoán bằng bằng chứng: file count, row groups, row count, cold/warm latency, FE/SE timings, query plan, cache state và quyền truy cập. Không lấy tỷ lệ FE cao làm chứng minh mọi biến/boolean filter đều nhanh và tương đương. Mẫu Red Slow/Red Fast có thể đổi nghĩa filter khi slicer đã chọn màu khác; tái dùng phát hiện modeling/context thay vì tạo câu gần trùng nữa.

Di chuyển một calculated column sang ETL mà vẫn Import cùng giá trị/cardinality **không bảo đảm giảm RAM**. Đo column size trước/sau; phân biệt giảm thời gian tính refresh với giảm dung lượng cột. Các thay đổi kiểu dữ liệu/độ hạt cũng phải giữ độ chính xác và yêu cầu nghiệp vụ.

Compaction native Delta đã giảm 12 active files → 1, vẫn 12 dòng/tổng 78. Nó không xóa 12 file cũ ngay. VACUUM có thể xóa file vẫn cần cho snapshot lịch sử đã quá retention, vì vậy back của thẻ nói không snapshot nào tham chiếu là sai. Lab cố ý dùng retention 0 trên fixture tự sinh để tái hiện mất historical read; không đưa lệnh đó thành khuyến nghị vận hành. [Delta utility](https://docs.delta.io/delta-utility/).

V-Order là tối ưu layout có trade-off theo workload, không là cam kết tốc độ/RAM. Fabric Spark workspace mới có cấu hình mặc định khác Warehouse; tài liệu profile và V-Order cũng có tên profile chưa đồng nhất. Không chép cấu hình profile không được kiểm. Delta-rs compaction **không kiểm V-Order**, Spark Fabric, Capacity Metrics, Query Insights hay throttling. [V-Order](https://learn.microsoft.com/en-us/fabric/data-engineering/delta-optimization-and-v-order), [profiles](https://learn.microsoft.com/en-us/fabric/data-engineering/resource-profiles-overview).

### Calculation groups, dynamic format string và field parameters

Giữ phân biệt calculation item/format/field selector/perspective/security. `SELECTEDMEASURE()` trong dynamic format string của chính measure được tài liệu Microsoft hiện hành cho phép; không đánh nhầm thành lỗi cú pháp. Ví dụ YTD/PY cần explicit base measures, date table, active relationship và yêu cầu lịch; không áp máy móc lên text/rank/ratio. Cách đếm 12 measure so với 4 item phải nói vẫn cần ba base measures.

Discourage implicit measures ngăn tạo implicit mới trong các luồng được mô tả, không có nghĩa mọi visual implicit cũ lập tức ngừng chạy. Cần thêm test hai calculation group có precedence khác nhau, format `%`/currency và selection rỗng/nhiều. Khi chỉ đổi hiển thị triệu, giá trị số gốc vẫn giữ nguyên; Display units của visual có thể làm hiển thị khác kỳ vọng. [Calculation groups](https://learn.microsoft.com/en-us/power-bi/transform-model/calculation-groups), [dynamic formats](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-dynamic-format-strings). Chưa chạy engine DAX hoặc UI Power BI, nên không nhận nghiệm thu các DAX snippet.

## Thực nghiệm và giới hạn

| Kiểm thực tế | Kết quả | Chưa chứng minh |
|---|---|---|
| delta-rs 1.7.0/pyarrow 26.0.1 | 12 file → 1; dữ liệu 12/78 không đổi; append thêm thành 13/91; object snapshot cũ giữ 12/78 cho tới update_incremental | Direct Lake framing, Fabric OPTIMIZE, V-Order, performance SLA |
| VACUUM fixture Delta riêng | Default guard từ chối 0 giờ; tắt guard chỉ trong fixture, xóa 12 file cũ; version cũ lỗi thiếu file, current đọc 13/91 | Chính sách retention an toàn cho hệ thống thật |
| Hai bảng Delta, ghi tuần tự có kiểm soát | 100/100 → 150/100 → 150/150 | Atomic multi-table transaction hoặc semantic-model framing nhất quán |
| Microsoft PQTest/Mashup native | 11/11 ca literal M đạt: biên partition, date movement, late update, delete, non-additive aggregation | Query folding SQL, Power BI service refresh, DAX, aggregation hit |

Scripts: [Delta](practice/check_delta_compaction.py), [M runner](practice/check_refresh_reference.py), [11 ca M](practice/refresh-window-cases.pq). Fixture được dọn; không truy cập source credential store hoặc D1; không seed/deploy. Receipt ghi hash nguồn, phiên bản engine và raw output. Không dùng exit 0 để nhận đã kiểm Fabric.

## Từng câu mới được đọc

| Bank/câu | Kết luận |
|---|---|
| semantic-1 Q1 | Mâu thuẫn 2 tỷ/F64; đề đổi stem, giữ mục tiêu chọn mode. |
| semantic-1 Q2 | Đáp án fallback phù hợp; explanation bỏ khẳng định chỉ DirectLakeOnly mới lỗi. |
| semantic-1 Q3 | Thiếu on SQL; đề làm rõ phạm vi DirectLakeBehavior. |
| semantic-1 Q4 | Đúng on OneLake; giải thích rõ on SQL không hỗ trợ composite thường, kể cả Import. |
| semantic-1 Q5 | Hợp lý xử lý file count; phân biệt compaction với V-Order và row count. |
| semantic-1 Q18 | Chọn incremental hợp lý; bổ sung initial load/late correction window. |
| semantic-1 Q19 | Đúng tham số Date/Time; giữ. |
| semantic-1 Q20 | Folding là nguyên nhân hợp lý trong hiện tượng đề mô tả; không tuyệt đối hóa mọi connector. |
| semantic-1 Q21 | Giữ đáp án aggregation, thêm điều kiện hit/security/grain. |
| semantic-1 Q22 | Giữ large format; thêm XMLA/capacity/permission, không đồng nhất hai tính năng. |
| semantic-1 Q23 | Giữ đáp án thêm calculated column; sửa lời khuyên ETL tự giảm RAM. |
| semantic-1 Q24 | Performance Analyzer phù hợp mục tiêu quan sát visual; giữ. |
| semantic-1 Q25 | Hướng đơn giản hóa hợp lý; cần kiểm correctness trước benchmark. |
| semantic-1 Q26 | MDX hierarchy phù hợp giới hạn hiện hành; giữ, dẫn bảng support theo ngày. |
| semantic-1 Q27 | Framing là ý đúng; bỏ cam kết thời gian, nói snapshot sau thành công. |
| semantic-1 Q28 | RLS không mặc nhiên bắt buộc fixed identity; đề bổ sung yêu cầu không cấp raw-data access cho consumers. |
| semantic-1 Q29 | Capacity/region/My workspace phù hợp mô tả hiện hành; cần kiểm availability theo tenant khi thực hành. |
| semantic-2 Q1 | Dual cần compatible DirectQuery source; làm rõ nguồn dimension/fact. |
| semantic-2 Q2 | Dynamic format string đúng; chưa chạy DAX/UI. |
| semantic-2 Q3 | Dense đúng mục tiêu xử lý ties, không sửa. |
| semantic-2 Q4 | SELECTEDVALUE dựa một distinct value trong filter context, không chỉ số lần click slicer; VALUES trả bảng, không phải mọi trường hợp đều lỗi. |
| semantic-2 Q5 | Context transition đúng khi key/relationship phù hợp; thêm giả thiết để người học kiểm. |
| semantic-2 Q6 | Shared/certified model giảm trùng, endorsement không tự bảo đảm dữ liệu đúng hoặc security. |
| semantic-2 Q7 | Hai đáp án giữ; bổ sung OneLake security/effective identity, không hiểu không SQL RLS là không cần quyền. |

[18 đề sửa cụ thể](storage-refresh-question-proposals.md), trong đó bốn stem cần duyệt ID; [52 nhận xét thẻ](storage-refresh-card-review.md). Không bổ sung article gần trùng data-eng; khi triển khai, liên kết nền tảng Delta/partition/grain đã có và chỉ giữ tình huống Fabric riêng.
