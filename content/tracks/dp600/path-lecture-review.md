# Review từng guide path DP-600 — 2026-12-04

Đã đọc toàn bộ 29 lesson/4 chapter hiện có. Chỉ ghi review và đề sửa; không đổi thứ tự, ID, guide, minutes, deck/domain hoặc tạo blueprint chưa được duyệt. Source path vẫn bằng snapshot kiểm kê. Các tuần dưới đây là nhóm nguồn hiện tại, chưa phải bậc năng lực đã nghiệm thu.

## Tuần 1 — 7 lesson, 175 phút khai báo

| Lesson | Nhận xét cụ thể và tiêu chí cần có khi sửa |
|---|---|
| exam-fabric-overview | Giữ đọc đề cương trước. Ba domain/trọng số phải là khoảng chính thức, phân biệt app 27/47/26 và 40 câu/70% với kỳ thi scaled 700. 25 phút đọc ba tài liệu rộng chỉ đủ survey; cần xác định entry SQL/Python/BI, công cụ và account/cost trước bài lab. Câu workload chung OneLake cần phân biệt storage integration từng loại, không dạy mọi workload mặc định ghi cùng Delta. |
| workspaces-onelake | Giữ identity/shortcut questions; trước thực hành cần biết tenant/workspace/item, path và auth. Yêu cầu vẽ identity thực thi ở shortcut và target, xác định quyền tối thiểu; cache/copy semantics tùy shortcut type. Chưa dạy workspace/item rights nhưng guide đã hỏi ai được truy cập: cần link phần chuẩn bị bảo mật trước, không đợi tới tuần 3 mới có safety baseline. |
| lakehouse-delta | Guide vẫn liệt kê default semantic model như một thành phần, trong khi library/deck đã ghi không còn tự tạo từ 05/09/2025. Cần đổi câu hỏi thành thành phần tự tạo và model tạo riêng. Managed table, external table và shortcut không đồng nhất; thêm kiểm path, log, read-only SQL endpoint và dữ liệu mẫu nhỏ có số row/tổng. |
| warehouse-tsql | Giữ surface/constraints nhưng không học thuộc danh sách unsupported không gắn ngày. NOT ENFORCED cần ví dụ dim duplicate gây fan-out, tái dùng data-eng/ingestion lab. Tách Warehouse DML với endpoint supported DDL. Cần SQL SELECT/JOIN/GROUP BY prerequisite trước đọc constraints/types; hiện chưa có entry check. |
| choose-data-store | Từ bắt buộc chọn Warehouse/T-SQL DML đầy đủ quá rộng: phải xét supported surface và transaction yêu cầu, không toàn SQL Server. So sánh bằng hai tình huống có input, latency, query pattern, quyền và team; giải thích vì sao hai lựa chọn còn lại kém phù hợp. Có thể dùng cùng dữ liệu đã đọc ở hai bài trước nhưng nhiệm vụ là quyết định kiến trúc, không lặp định nghĩa. |
| dataflows-gen2 | Đọc destinations/staging nên giới hạn một source và một destination có quyền. Cần Power Query/schema/null/join baseline hoặc bài M chuẩn bị trước. Thêm tiêu chí count/types/rejected rows, nguồn credential riêng; staging/Fast Copy là điều kiện cần thử/đo, không mặc định bật là nhanh. Không nhồi toàn M vào guide. |
| pipelines-mirroring | Gộp control flow, Copy, mirroring và stream discovery quá nhiều cho 25 phút và chưa có CDC baseline. Nên tách focus khi blueprint được duyệt hoặc xác định đây là survey, thực hành sau. Tiêu chí phân biệt batch copy/CDC/stream, freshness/cost/retry semantics bằng bảng nhỏ; không hứa mirroring vào Warehouse hay mọi hệ thống đều free. Tuần chưa có lesson `w1-checkpoint` hoặc mốc thực hành đo được. |

## Tuần 2 — 7 lesson, 175 phút khai báo

| Lesson | Nhận xét cụ thể và tiêu chí cần có khi sửa |
|---|---|
| notebooks-pyspark | Đầu vào Python, DataFrame/schema, JSON/CSV và SQL chưa được nêu; từ starter/custom pool sang write Delta là bước nhảy lớn. Tái dùng fixture Spark ingestion đã chạy: expected O1=12/O3=5/O5=2, quarantine và total=19. Lưu artifact/log nhưng không coi Spark local chứng minh Fabric/OneLake/notebookutils. Pool/licensing và credential access cần chuẩn bị. |
| power-query-m | let/in/types/functions/joins/null/dedup/folding quá rộng. Chia focus sau duyệt, giữ guide là việc cần làm và link M library. Dùng fixture native M đã có: type conversion, culture, sorted-buffered distinct/group, null/error; folding chỉ kiểm với backend thực, không từ M literal test. Câu bước nào làm mất folding cần connector/query context, không câu trả lời cố định. |
| tsql-transform | Title có MERGE nhưng guide không yêu cầu MERGE/version/dedup cụ thể. Cần quyết định tách SQL query cơ bản với publish/upsert nâng cao. ROW_NUMBER cần order tie-breaker; COALESCE không biến mọi missing value thành số 0 đúng nghiệp vụ. CTAS/COPY/INSERT và endpoint TVF cần target/schema/auth/support rõ. |
| kql-basics | Sáu operator, RTI components và OneLake availability trong 25 phút chỉ đủ nhập môn. Link hiện tại library có một code block lỗi ghép hai queries; cần sửa sau duyệt trước coi là copy-run exercise. Dùng data schema/expected grouped counts để kiểm, native parser chỉ bind. Tránh dựng thêm bài giống data-eng; phần riêng là KQL semantics và Eventhouse lag/security. |
| star-schema | Grain phải vào trước surrogate/SCD và join facts; schema kỹ thuật không phải alias. Tái dùng data-eng order/line shipping/SCD2 với expected counts/totals, rồi ánh xạ Fabric. Không đòi người mới triển khai SCD2 production chỉ sau một buổi đọc. Cần ghi checkpoint grain/key trước semantic model. |
| semantic-storage-modes | Nhận biết bốn modes khác tự cấu hình/test. Chuẩn bị relationship/identity/Delta versions; không cho dùng số rows/SKU vượt guardrail hoặc coi paging memory là fallback. Guide framing cần tiêu chí last successful refresh/freshness. Nên link learn `direct-lake-fallback` đang có thay chỉ đọc nhiều docs, nhưng chưa thêm link vào YAML lúc này. |
| relationships-composite | Bridge/many-to-many/filter direction/active relationship cần schema mẫu và expected totals, không chỉ tên khái niệm. Large-format resource là chủ đề khác quan hệ, chuyển scope khi duyệt. Dùng joint-account reference 100/300/total300 vs sum per-customer400 để hiểu non-additivity; chưa có DAX engine proof. Tuần chưa có checkpoint theo quy ước. |

## Tuần 3 — 7 lesson, 175 phút khai báo

| Lesson | Nhận xét cụ thể và tiêu chí cần có khi sửa |
|---|---|
| dax-filter-context | Đầu vào explicit measure, row/filter context và model sample cần rõ. Bỏ mẹo tránh mọi FILTER(table); Red rewrite có thể đổi nghĩa khi Blue slicer. Tiêu chí đúng với empty/single/multi filters, subtotal và RLS trước performance. Tái dùng library/cases đã review, chưa viết DAX lecture trong guide. |
| dax-iterators-variables | Iterator, VAR, rank và windowing trong một slot quá dày. VAR đánh giá trong context nơi khai báo, không tự tính lại sau context change; window cần order/partition/tie policy. Khi chia, giữ ID gốc cho mục chính; bất kỳ lesson mới/thay ID theo blueprint phải trình duyệt, không tự split source. |
| dax-time-intelligence | Câu date table marked cần giới hạn classic vs calendar-based. Đầu vào date coverage/relationship, fiscal/calendar/grain; test incomplete periods, leap day và blank denominators. YoY% cần explicit base measure và expected sample, không nhận parser/SQL reference thay engine DAX. |
| calculation-groups | Title có dynamic format nhưng guide chưa yêu cầu kiểm numeric result vs display. Cần explicit base measures, date table, item selection/precedence và visual display-units tests. Field selector khác calculation logic, perspective không security. Link library/learn chung, không lặp ba bài định nghĩa. |
| incremental-aggregations | Hai kỹ thuật và hybrid table không gói thành một bài lab 25 phút. Nhận diện read-only history, half-open ranges, initial load/late update/delete; aggregation cần grain/security hit test. M lab 11 ca chỉ kiểm phép tính/selection, không Service refresh/aggregation hit. Tách learning/practice budget sau duyệt. |
| security-workspace-item | Nguyên tắc quyền tối thiểu cần được dùng trước các bài nạp/ghi dữ liệu; tuần 3 có thể đào sâu thay là lần giới thiệu đầu tiên. Viewer role tự nó không có ReadAll nhưng còn item/OneLake grants khác. Yêu cầu lập bảng effective permissions từ mọi nguồn và negative test, không chỉ thuộc tên role. |
| security-rls-ols-cls | Sáu resources và ba engine security là workload lớn, cần chia scope. Kiểm user-region mapping, read-only Viewer, writer bypass, nhiều role, raw path và export. CLS GRANT không thu hồi broad access; SQL/model/OneLake rules không thay nhau. PostgreSQL reference đã chạy không là Fabric validation. Tuần chưa có checkpoint theo quy ước. |

## Tuần 4 — 8 lesson, 200 phút khai báo

| Lesson | Nhận xét cụ thể và tiêu chí cần có khi sửa |
|---|---|
| labels-endorsement | Ba cơ chế khác nhau; bổ sung protection access-control policy gắn label và supported export paths, không coi label chỉ là badge. Certification cần quyền/reviewer policy; lineage có scope/coverage. Một bài đọc có thể survey, còn lab export/rights/impact cần budget và tenant phù hợp. |
| git-deployment | Chuẩn bị Git diff/branch/merge/PR, PBIP layout và quyền workspace/repo. Git không là backup rows; paired target giữ ID riêng khi update. Yêu cầu kiểm target binding/credentials/role membership/freshness sau deploy. Native Git conflict/abort/revert đã chạy nhưng chưa Fabric Git integration/deployment. |
| xmla-tools | Câu tại sao một số thao tác chỉ làm được qua XMLA quá tuyệt đối vì UI/TMDL/REST tiến hóa. Hỏi use case/quyền/endpoint mode thay vì định nghĩa độc quyền. Tool names không chứng minh deploy giữ partitions; Build không luôn đủ cho tracing/DMV. Chưa có XMLA runtime; không hứa bài local hoàn tất phần service. |
| performance | Gộp Delta layout, retention, fallback và visual/SQL diagnosis rất rộng. Chọn một incident có baseline và tách correctness khỏi timing; compaction 12→1 không tự chữa row count/memory/auth error. VACUUM có thể làm mất history. Cần ôn storage/security trước và không chạy maintenance destructive trên bảng người dùng. |
| monitoring-capacity | Phân biệt operation class, smoothing accounting với execution contention; Warehouse SQL không mặc định interactive vì người bấm. Kiểm CU/timepoint và run ID, scope quyền/retention trước kết luận root cause. Không gửi alert thật hoặc scale/pause capacity trong reviewer lab. |
| final-review | Bài ôn không deck/domain là có chủ đích, nhưng cần tiêu chí chọn nội dung ôn từ error log, confidence và delayed retrieval, không chỉ tỷ lệ nhớ thấp. Liên kết source lesson/library theo lỗi và kiểm lại bằng câu chưa xem gần đây. Không tạo thêm article tóm tắt gần trùng mọi bài trước. |
| mock-exam-1 | Guide yêu cầu 40 câu/100 phút, source minutes=25. Worker thật với source fixtures chọn 40 unique IDs, 6.000 giây, pass_pct=70; cần sửa metadata thời lượng và thêm chữa bài/decision log khi được duyệt. 70% là ngưỡng luyện nội bộ, không scaled 700. Hai mock không bảo đảm hai đề độc lập. |
| mock-exam-2 | Metadata cũng 25 phút dù cùng cấu hình mock100. Không lấy điểm tăng vì nhớ câu làm bằng chứng thành thạo: giữ log repeat/new và thực hành chuyển ngữ cảnh. Ngày 26/12 cố định chưa được xác minh là lịch cá nhân. Cần remediation theo chủ đề, chưa có checklist mốc chapter/bậc hoặc mini-project đạt số liệu. |

## Kiểm cấu trúc và thời lượng

Nguồn có 29 IDs duy nhất, 4 chapter theo tuần (7/7/7/8), tất cả `minutes:25`: 725 phút = 12 giờ 05. Nếu hai mock dùng đúng 100 phút theo track config/guide, tổng tối thiểu là `27×25 + 2×100 = 875 phút` = 14 giờ 35, **chưa gồm** chữa bài, flashcards hằng ngày, setup, lab và practice. Tuần 4 tăng 200→350 phút chỉ với điều chỉnh này. Chưa ghi một tổng learning/practice như thể đã được duyệt.

Không có lesson ID kết thúc `-checkpoint` (thiếu cả bốn chapter theo quy ước). Chưa có bậc năng lực/điều kiện vào-ra/mini-project/checklist nghiệm thu đúng objective. Các bài SQL/Python/M/Git/identity là kiến thức đầu vào chưa thành entry checks; cần tái dùng data-eng foundations và thêm phần Fabric-specific khi duyệt blueprint.

Domain trên 26 lesson: maintain7, prepare11, semantic8; ba lesson review/mock không deck/domain. Đây là phân bố lesson tag, **không phải** thời lượng thi hoặc blueprint weights. Mọi domain được tag có câu nguồn: không có lỗi empty-domain như Kafka. Có 29 resource links tới library hiện hữu, 73 external URLs duy nhất GET200 lần kiểm này; HTTP200 không chứng minh bài đó đúng/người học có tenant/không mất phí. Không có resource `/learn/` trong path, nên tám learn diagrams hiện có chưa được path dẫn trực tiếp.

## Thử hàm worker và giới hạn

[Runner](practice/check_path_exam.mjs) chạy thân `createExam`, `apportion`, `loadTrack` và util functions hiện tại với pool148 từ YAML, DB adapter in-memory. Ba short test/domain chọn đúng10, không timer, pass70. Hai long test chọn40 unique IDs/de, timer6000s, maintain11/prepare19/semantic10. Hai đề ở lượt chạy được ghi có 11 IDs giao nhau; đây là quan sát của lượt chạy, không tỷ lệ overlap cố định. Short priority kiểm ưu tiên câu sai trước câu chưa gặp rồi câu đã đúng; invalid domain trả400.

Không mở browser hoặc ghi live D1, không gọi AI, không đánh giá kiến thức người học, không seed/deploy. Kết quả 40/100 đủ chứng minh mismatch với path25, chưa đủ nhận app flow/timer/end-to-end hay đề thi thật. Hash worker/util và source fixture được ghi trong `practice/runtime-evidence/path-exam-check.json`; links/source inventory ở `path-link-audit.json`.

## Việc chưa được duyệt

Cần duyệt kiểm kê Bước0 trước cấu trúc blueprint/track point theo objective; chưa tự tạo chapter/bậc mới. Các sửa source cụ thể đã tập hợp ở [question decisions](question-review-decisions.md) và từng báo cáo library/learn/card. 16 stem, archive thẻ trùng và các thay đổi ID vẫn chưa được áp dụng. Review path không làm các proposal này thành đã duyệt. Rà trùng semantic toàn track, ví dụ thiếu và nghiệm thu thực hành vẫn còn việc.
