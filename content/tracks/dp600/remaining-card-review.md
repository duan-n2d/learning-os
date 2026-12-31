# Review 81 thẻ nguồn còn lại — chưa sửa nội dung

Mỗi dòng gắn front/ID nguồn và nhận xét riêng; không nhận các deck đã sửa/đạt.

## dp600-dax — 28 thẻ

| # | Front | ID | Nhận xét |
|---|---|---|---|
| 1 | Row context vs filter context | `s_ba5e88028ff01f62` | Giữ row/filter context; thêm ví dụ hai dòng và slicer để tách context khỏi transaction isolation. Row context không tự lọc bảng liên quan như filter context. |
| 2 | Context transition | `s_08fc4a1992386365` | Context transition đúng ý chính; cần unique key/active relationship và kiểm duplicate customer. Tái dùng modeling lab, không tạo bài gần trùng. |
| 3 | CALCULATE hoạt động thế nào? | `s_959e1c357e777183` | Nêu rõ filter cùng cột bị thay trừ KEEPFILTERS; không diễn đạt mọi filter argument trên cùng cột đè nhau tuần tự. Cần DAX engine test nhiều filter/context. |
| 4 | ALL vs REMOVEFILTERS | `s_d545e57990e9937f` | Giữ modifier vs table expression; thêm scope ALL cột khác ALL bảng và blank/expanded-table effects. Không mặc định REMOVEFILTERS bypass RLS. |
| 5 | ALLEXCEPT | `s_122dfc71160ca7e2` | Giữ cú pháp; ALLEXCEPT không tự tạo Year filter nếu chưa có. Phải kiểm subtotal và cột ngày khác để tránh denominator sai. |
| 6 | KEEPFILTERS | `s_6dc4e7c2bd67ad4a` | Giữ phép giao; ví dụ Blue slicer với Red filter có thể cho BLANK thay vì Red total. Reference SQL chỉ kiểm tập, không chạy DAX. |
| 7 | Vì sao tránh FILTER(bảng) làm filter của CALCULATE? | `s_9131e429a82fe3a5` | Không biến best practice thành luật bỏ mọi FILTER. Rewrite fact-table filter sang dimension filter có thể đổi nghĩa; cần correctness matrix trước timings. |
| 8 | Iterator function | `s_060ef5b4bf31f72a` | Giữ iterator; không phải mọi hàm hậu tố X đều chỉ là cộng số hoặc mọi iterator đều chậm. Ví dụ Qty*Price phải đúng grain và currency precision. |
| 9 | Variables VAR/RETURN | `s_cad8175d06ff7c20` | Biến đánh giá trong context nơi khai báo, không tự được tính lại khi CALCULATE thay context. Hiệu năng có điều kiện, không hứa nhanh hơn mọi biểu thức. |
| 10 | DIVIDE vs toán tử / | `s_06da3fd57e9d5986` | Giữ zero/blank denominator và alternate result; phân biệt yêu cầu trả BLANK với zero. Không thay mọi phép / khi denominator hằng an toàn chỉ để theo mẹo. |
| 11 | SAMEPERIODLASTYEAR | `s_12fa2ace73235d50` | Giới hạn classic date-column vs calendar-based hiện hành; thêm date table/relationship và leap-year/year-end cases. Không khẳng định mọi overload có cùng yêu cầu. |
| 12 | TOTALYTD | `s_9639ef2df649e242` | Giữ YTD/fiscal end; kiểm đúng vị trí filter/year_end_date, locale và overload trước nhận snippet. Không dùng SQL reference để chứng minh DAX engine. |
| 13 | DATEADD | `s_5aeeaf6ec5bfd2e2` | Giữ date shift; calendar-based có thêm khả năng/tham số theo docs hiện hành. Test selection không liên tục và month boundary; chưa chạy DAX. |
| 14 | DATESINPERIOD | `s_177da39853df391d` | Giữ rolling period; xác định last visible date vs last fact date và partial period. Ba tháng không đồng nghĩa 90 ngày trong mọi lịch. |
| 15 | DATESYTD, DATESMTD, DATESQTD | `s_69da49cfc4adcf3b` | Giữ tập ngày làm filter, không phải scalar total. Nêu classic/calendar scope và thời điểm trong context khác đồng hồ hệ thống. |
| 16 | Yêu cầu của date table cho time intelligence | `s_44c3905939aed097` | Yêu cầu hiện tại mô tả classic time intelligence; không áp tuyệt đối sang calendar-based. Giữ unique/coverage tests trước bài cần dùng. |
| 17 | SELECTEDVALUE | `s_f5d508cfd6684693` | Giữ đúng một distinct value, alternate khi zero hoặc nhiều. Nhãn Nhiều năm không mô tả chính xác empty filter context. |
| 18 | HASONEVALUE và ISFILTERED | `s_136a44fb957c855a` | HASONEVALUE khác ISINSCOPE/ISFILTERED. Thêm subtotal, cross-filter và direct filter cases để tránh suy một distinct value là đang ở hierarchy level đó. |
| 19 | RELATED vs RELATEDTABLE | `s_099f4065f03ed14d` | RELATED/RELATEDTABLE cần relationship/cardinality phù hợp; không truyền qua mọi limited relationship. Kiểm context và hướng liên kết, không chỉ one/many bằng tên bảng. |
| 20 | LOOKUPVALUE | `s_6d054c4a2196b179` | LOOKUPVALUE không chỉ khi không có quan hệ; nêu zero match, nhiều match cùng result và conflicting results. Không dùng scalar lookup cho user nhiều region. |
| 21 | SUMMARIZE vs SUMMARIZECOLUMNS vs ADDCOLUMNS | `s_0b84abdf566f550d` | SUMMARIZE có thể thêm named expression; lời khuyên không nên khác không hỗ trợ. SUMMARIZECOLUMNS không chỉ dùng trong query, phụ thuộc engine/context support. |
| 22 | TREATAS | `s_f79c26395e39f8da` | TREATAS truyền tập filter đúng số/thứ tự cột, không tạo physical relationship hoặc tự bảo đảm referential integrity. Kiểm unmatched keys và RLS. |
| 23 | Window functions: OFFSET, INDEX, WINDOW | `s_7bb79ce411abc73d` | OFFSET/INDEX/WINDOW cần order/partition/tie/match context rõ; YearMonth text phải sắp xếp đúng chronology. Chưa native DAX test nên không nhận snippet đã chạy. |
| 24 | RANKX | `s_0e6df4b7ef2038fb` | Giữ Dense/Skip; thêm ties, blank, numeric precision và ALL scope. Không lấy rank của distinct product name nếu tên không unique để suy product-key rank. |
| 25 | Information functions thường dùng | `s_3af5236255567ffa` | Giữ information-function use cases; CONTAINS là membership/table khác CONTAINSSTRING substring, ISINSCOPE khác HASONEVALUE. Cần ví dụ riêng thay danh sách học thuộc. |
| 26 | USERPRINCIPALNAME() và USERNAME() | `s_1bf5d6bc7c2664b5` | UPN là identity string, không mặc nhiên email bền hoặc mã vùng. Cần guest/case/mapping và account rename test; không so Region=UPN nếu Region là EU. |
| 27 | DAX query: EVALUATE, DEFINE | `s_033c6dd593ac57a4` | Giữ EVALUATE table và DEFINE query-scoped definitions; cần schema/measure names thực. Syntax mẫu chưa được DAX engine chạy, không nhận query result. |
| 28 | BLANK trong DAX | `s_1b58a012fd0b9bf5` | BLANK không phải NULL/zero/empty string hoán đổi tự do. Phân biệt = với ==, ISBLANK, arithmetic/visual settings; sửa claim visual luôn ẩn mọi dòng blank. |

## dp600-rti-kql — 27 thẻ

| # | Front | ID | Nhận xét |
|---|---|---|---|
| 1 | Real-Time Intelligence (RTI) gồm những thành phần nào? | `s_92c1c375c09cf421` | Giữ danh sách RTI nhưng gắn ngày/version cho tên feature. Không dùng thuộc lòng component list thay bài ingestion/query có đầu ra kiểm được. |
| 2 | Eventhouse là gì? | `s_909c83a7e5e6e52d` | Giữ Eventhouse/KQL databases; SQL dialect hỗ trợ một phần không đồng nghĩa đầy đủ T-SQL Warehouse. Chọn theo workload/latency chứ không chỉ từ time-series. |
| 3 | Eventstream | `s_2d7d27a6429a7c60` | Eventstream còn join/aggregate/window, không chỉ routing nhẹ. Reference-data join có scope/preview; không phủ nhận join trong distractor prepare-4 Q9. |
| 4 | Khi nào chọn Eventhouse thay vì lakehouse? | `s_e54133a0a6ed2a2b` | Eventhouse phù hợp telemetry; Lakehouse cũng hỗ trợ streaming. Bổ sung query latency, throughput, lifecycle và engine skill, tránh streaming=Eventhouse/batch=Lakehouse tuyệt đối. |
| 5 | OneLake availability của KQL database | `s_d01e39fd60c74b75` | OneLake availability tạo Delta representation có độ trễ/schema/security riêng; không hứa atomic zero-copy/instant visibility. Current docs có near-real-time và legacy delayed batching. |
| 6 | KQL cơ bản: where và project | `s_dca6eb8a10436aad` | Snippet where/project được official parser bind với schema khai báo; chưa chạy query trên data engine. Timestamp/Level type và freshness phải test thực. |
| 7 | KQL: summarize | `s_d20446d54e76550e` | Giữ summarize; dcount/percentile là các phép ước lượng theo hàm/accuracy, không đồng nhất mọi aggregate với exact SQL result. Kiểm empty groups/nulls. |
| 8 | KQL: bin() và time series | `s_df834589be6fb98f` | bin là bucket, không tự tạo sliding window hoặc điền bucket rỗng. Parser kiểm cú pháp, còn UTC/timezone/late events và missing buckets cần runtime data test. |
| 9 | KQL: extend | `s_1c7d4525e43af577` | extend giữ cột khác nhưng có thể thay cột cùng tên, không luôn thêm cột mới duy nhất. Kiểm types/column collision và pushdown. |
| 10 | KQL: top và take | `s_d4489ad542c9f5d9` | take không có thứ tự bảo đảm; top cần direction/tie policy. Không dùng tốc độ nhanh làm guarantee hoặc nhận deterministic top khi tie không tiebreaker. |
| 11 | KQL: join | `s_5d72040be5fb6f98` | Default innerunique dedup phía trái, có thể mất fact rows nếu vô tình để default. Join kind phải chọn trước khi tối ưu nhỏ-trái/broadcast/shuffle; không đổi phía tùy tiện với leftouter. |
| 12 | KQL: toán tử sắp xếp | `s_d4bff1172335e1de` | Giữ order/sort alias; thêm sort key đủ unique để pagination/top deterministic, null ordering theo yêu cầu. Chưa đo runtime. |
| 13 | KQL: lọc chuỗi | `s_2f0a9ea27fa86286` | has token khác contains substring, không là rewrite tương đương. Ví dụ alpha-beta với alpha vs pha cần expected truth table; hiệu năng phải đo. |
| 14 | KQL: ago() và between | `s_231cd4b387e5622f` | Giữ ago duration; between bao gồm cả hai biên, có thể trùng event giữa cửa sổ kề. Dùng half-open khi cần partition/window không overlap. |
| 15 | KQL: render | `s_70204a0c1aa8ff89` | render là chỉ thị hiển thị, client hỗ trợ loại biểu đồ khác nhau. Parser pass không chứng minh chart render trong Fabric dashboard. |
| 16 | KQL: let | `s_72565fae9be8f02f` | let bind tên với biểu thức, không tự materialize/cache kết quả. Nếu cần cùng một lần tính dùng materialize/toscalar phù hợp và giới hạn resource. |
| 17 | KQL: mv-expand và parse_json | `s_3663f59603a8302e` | parse_json có thể giữ malformed string dưới dynamic, không tự guarantee schema; mv-expand có thể nhân dòng hoặc bỏ empty array. Cần expected rows và type casts. |
| 18 | Update policy trong KQL database | `s_ab124d190eae7f42` | Update policy chạy lúc ingestion với transactional/configuration implications; không tự transform lịch sử trước khi bật hoặc mọi batch lỗi đều rollback như kỳ vọng. |
| 19 | Materialized view trong KQL database | `s_3f2045975b635679` | Materialized view hỗ trợ aggregate có giới hạn; query full view khác chỉ materialized part. Không hứa mọi arbitrary query đều materialize hoặc always fresh không đo lag. |
| 20 | Retention và caching policy | `s_9cda9e2e7ceac2d9` | Retention là lifecycle, cache là performance; cache không tự đổi quyền hoặc guarantee data retained. Kiểm hot/cold horizon và deletion/ingestion semantics. |
| 21 | Kết nối eventhouse với semantic model | `s_4cc31c8d1b4421da` | Giữ DirectQuery vs Delta/Direct Lake; cần supported connector/identity/schema sync/freshness. Không coi bật availability xong model tự tạo và có quyền đọc. |
| 22 | Real-Time dashboard | `s_e6ecce49751cde1e` | Giữ dashboard refresh options nhưng client setting/service support/latency cần kiểm. Auto-refresh không đồng nghĩa every event exactly once chart update. |
| 23 | Activator | `s_2e35e1de24d88266` | Activator cần condition/window/state/cooldown và idempotent action. Không thử gửi mail/Teams hoặc gọi Fabric item thật trong lô review. |
| 24 | Queryset | `s_8bc325e1e6aaef7c` | Giữ saved queryset; schema, permission và SQL subset khác Warehouse. Một saved query không tự lưu data snapshot. |
| 25 | Real-Time hub: các loại luồng có thể khám phá | `s_d88330d85e73a3c4` | Hub discovery phụ thuộc quyền/discoverability/connector support; không thấy mọi private stream tenant và không tự cấp quyền đọc. |
| 26 | arg_max dùng để làm gì trong KQL? | `s_0917eeaba1615c8d` | arg_max trả một row tại max theo group; tie timestamp cần business tiebreaker nếu muốn latest deterministic. Không suy top 1 toàn bảng thay per-key. |
| 27 | Sự khác nhau giữa KQL và SQL cú pháp | `s_1f9e2d16ac778ec0` | Giữ pipeline syntax; đừng dùng có dấu | là đủ xác định ngôn ngữ trong mọi string. Case-sensitive symbol đã được parser tái hiện với events/Events. |

## dp600-warehouse-tsql — 26 thẻ

| # | Front | ID | Nhận xét |
|---|---|---|---|
| 1 | Fabric Warehouse lưu dữ liệu ở đâu? | `s_f6a41feb175719ed` | Giữ OneLake Delta và managed distributed SQL engine; không có index user-managed khác không có engine optimization. Không áp warehouse rules sang SQL database in Fabric. |
| 2 | Warehouse hỗ trợ transaction thế nào? | `s_96350a101b9fb3a0` | Multi-table transactions là điểm khác Delta single-table; test isolation/conflicts cần Warehouse thật, không lấy PostgreSQL/SQLite thay proof engine Fabric. |
| 3 | Mức cô lập (isolation level) của Warehouse | `s_d4d79b971f548f68` | Snapshot isolation và không hỗ trợ SET TRANSACTION ISOLATION LEVEL theo surface hiện hành. Không suy không có write conflict/retry hoặc mọi statement thấy cùng snapshot ngoài transaction. |
| 4 | Những thứ KHÔNG hỗ trợ trong Warehouse (theo T-SQL surface area) | `s_1e2f15784f296fb8` | Danh sách unsupported dễ lỗi thời; current surface vẫn liệt kê materialized views/triggers/CREATE USER/recursive/SET ROWCOUNT. Gắn URL/ngày, không gom preview thành unsupported tuyệt đối. |
| 5 | Những thứ ĐÃ hỗ trợ trong Warehouse | `s_10322e6a505f7124` | GROUP BY ALL/QUALIFY/identity được docs hiện hành nêu. Hỗ trợ không là toàn bộ SQL Server syntax; preview state/runtime phải kiểm trước snippet. |
| 6 | PRIMARY KEY, UNIQUE, FOREIGN KEY trong Warehouse | `s_5457d9f0910ccb89` | NOT ENFORCED không kiểm data quality; join trên dim duplicate vẫn fan-out. Tái dùng ingestion tổng 19→31 và SCD2 test, không thêm câu lặp NOT ENFORCED. |
| 7 | CTAS trong Warehouse | `s_df5816b5fea238ba` | CTAS đúng; dim_date duplicate làm tổng sai, grain theo DateKey phải là đầu ra chủ đích. Schema/type/permission và atomic publish cần kiểm. |
| 8 | COPY INTO | `s_e2f31f2ca8077bc7` | COPY INTO cần source auth/file format/schema và error policy; không mọi pipeline Copy bắt buộc dùng cùng internal path. URL ví dụ không truy cập thật. |
| 9 | Cross-database query trong Fabric | `s_bbc04173fab49825` | Cross-database access không cấp quyền tự động; scope same-workspace/cross-workspace shortcut/support cần rõ. Mỗi source identity và schema phải kiểm. |
| 10 | Warehouse khác SQL analytics endpoint ở chỗ nào? | `s_d48eae065d5ab94b` | Warehouse không phải đầy đủ mọi DML/DDL của SQL Server. Mirrored database data source không mặc định cho Spark ghi ngược; phân biệt Lakehouse endpoint với mirrored item. |
| 11 | Zero-copy clone | `s_ebe32f35d9e39bf6` | Clone metadata references không là backup độc lập khỏi source/lifecycle/retention. Cần kiểm write independence và restore horizon ở đúng Fabric engine. |
| 12 | Time travel trong Warehouse | `s_6fdabe2847e58897` | Time travel trong retention cần UTC/current supported syntax/quyền. Hard-coded ngày 01/11 có thể ngoài retention vào ngày đọc; dùng relative lab timestamp vừa tạo khi triển khai. |
| 13 | Warehouse snapshot | `s_6da5b17f7ebd8739` | Snapshot read-only hữu ích nhưng quyền/lifecycle/retention/cross-item consistency cần kiểm. Không đồng nhất snapshot isolation với warehouse snapshot artifact. |
| 14 | Data masking trong Warehouse | `s_118e623081ffd42a` | DDM không phải hard security boundary; UNMASK/roles/inference phải xét. SQL mask không bảo vệ Direct Lake/OneLake raw path. |
| 15 | Row-level security trong Warehouse | `s_331c24a63f2542ed` | Back nói FILTER/BLOCK trong Warehouse quá rộng: block predicates chưa hỗ trợ theo Fabric note. Ví dụ Region=USER_NAME cần map đúng Region/identity; không chỉ sửa cú pháp. |
| 16 | Column-level security trong Warehouse | `s_aebec307968d32dd` | Column GRANT không thu hồi broad SELECT từ role khác. Tái dùng security tổng quyền, cần negative SELECT Salary/SELECT * bằng principal thật. |
| 17 | Kiểu dữ liệu nào KHÔNG được hỗ trợ cho bảng Warehouse? | `s_c1eb3f733e96a693` | Datatype/max-size/precision là feature matrix theo ngày, cần conversion tests trước migration. Không coi varchar UTF-8 giữ nguyên mọi nvarchar size/length semantics. |
| 18 | Collation mặc định của Warehouse | `s_336c5f44f4dc6991` | Collation có cấu hình/default scope theo warehouse/endpoint; không hứa mọi item luôn BIN2. Kiểm identifier vs string comparison và tiếng Việt/case/Unicode. |
| 19 | Time travel trong Warehouse cần quyền gì? | `s_d56ca703e26ead87` | Mọi workspace role không có nghĩa bỏ qua security hoặc truy vấn được mọi table ở mọi trạng thái. Retention/fractional seconds cần official current source và real timestamp test. |
| 20 | Cách nạp dữ liệu vào Warehouse | `s_5f31d6417a06e792` | Mirroring tạo mirrored database item, không tự là direct ingestion vào Warehouse; có thể query/copy/CTAS từ mirror theo quyền. Phân biệt replication với Warehouse sink. |
| 21 | Stored procedure trong Warehouse dùng làm gì trong ETL? | `s_fde49cfdbb236e28` | Stored procedure đóng gói ETL không tự bảo đảm atomicity; BEGIN/COMMIT/rollback và retry phải thiết kế. MERGE cần dedup/version guards và idempotency. |
| 22 | Query insights views | `s_5262bb2060237467` | Gần trùng performance-monitoring #16 Query insights. Đề giữ thẻ Warehouse #22, archive thẻ performance #16 sau duyệt; scope/retention/quyền vẫn cần bổ sung. |
| 23 | Automatic statistics trong Warehouse | `s_f231766d88deafc5` | Automatic stats không loại nhu cầu theo dõi stale/skew; single-column manual support theo docs. Không gán mọi query chậm cho thiếu stats. |
| 24 | sp_rename dùng để làm gì trong Warehouse? | `s_cfcd1bc7aa4b35f7` | sp_rename đổi metadata không tự sửa mọi dependent query/report; cần impact analysis và contract tests. Kiểm support surface trước đổi production schema. |
| 25 | ALTER TABLE nào được hỗ trợ trong Warehouse? | `s_63975b907dab06d9` | ALTER TABLE support/preview đổi nhanh; gắn ngày URL và thử nullable/default/type conversion/rollback trên fixture Fabric. Không coi mọi thao tác ngoài list vĩnh viễn bị cấm. |
| 26 | Khi nào chọn Warehouse thay vì lakehouse? | `s_50dcbfc77e28b4f1` | Giữ chọn theo SQL/multi-table transaction/team; bỏ DML đầy đủ như mọi SQL Server. Warehouse data trong OneLake không cho Spark tùy ý ghi ngược managed files. |
