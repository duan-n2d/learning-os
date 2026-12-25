# Review medallion, mô hình và context — chưa áp dụng sửa nguồn

Ngày 2026-12-04. Lô này đọc hai learn/14 step/6 check, bốn library, hai deck/56 thẻ và 26 câu liên quan. Đã chạy Microsoft Mashup/PQTest thật và dùng lại test modeling/SCD2 của data-eng; chưa có bằng chứng thực thi DAX hoặc semantic model Fabric. Không đổi nguồn/ID, không seed/deploy.

## medallion-in-fabric — 7 step/3 check

| Step | Nhận xét và đề sửa |
|---|---|
| 1. Tách nguồn/báo cáo | Medallion là một pattern hữu ích, không phải bắt buộc mọi nguồn→report đều có ba bản sao vật lý hoặc cứ đọc nguồn là báo cáo vỡ. Nêu contract/schema/freshness cụ thể và lý do cần các lớp. |
| 2. Bronze | Raw append và metadata là mô hình thông dụng; bỏ hứa “luôn có bản gốc”: retention, xóa PII, nguồn sửa/xóa, dữ liệu/schema/code/version còn lưu quyết định khả năng rebuild. Snapshot nguồn và event log không cùng ý nghĩa. |
| 3. Điều phối | Pipeline không tự tạo atomic commit xuyên bronze/silver/gold. Dạy retry/idempotency, range, checkpoint và gate trước publish; node orchestration `kind: queue` dễ lẫn với message queue, cần đề sửa nghĩa sau duyệt. |
| 4. Silver | Khử trùng phải theo grain/key/version, không chọn một dòng bất kỳ; ép kiểu có error/quarantine. Các rule pass được không chứng minh bảng đúng mọi nghiệp vụ. Dùng lại lab Spark lô trước và native M dưới đây. |
| 5. Gold | Fact/dimension có thể ở grain chi tiết; gold không bắt buộc đã aggregate. Quyết định measure additive/semi-additive, SCD2, unknown và ownership trước chọn Lakehouse/Warehouse. |
| 6. Semantic model | “Chỉ cần reframe” chưa đủ: cần publish các bảng/metadata nhất quán, quyền/identity, schema và framing/guardrail. Direct Lake có data trong RAM, không phải không có cache hoặc không có mọi bản sao. |
| 7. Tổng kết | Chạy lại một lớp vẫn có thể ảnh hưởng downstream; quyền theo lớp phải thực thi, không tự có vì đặt tên bronze/silver/gold. Ghi version input/logic/output và đối soát sau rebuild. |

Ba check chọn lớp theo mô hình đang dạy là hợp lý. Why bronze phải giới hạn khả năng tái dựng; silver/gold là phân trách nhiệm logic, không cấm mọi validation sớm ở bronze hoặc detail fact tại gold.

## star-schema-semantic-model — 7 step/3 check

| Step | Nhận xét và đề sửa |
|---|---|
| 1. Bảng rộng | Star schema giúp quản lý grain/filter/usability; không hứa mọi flat table luôn to/chậm hơn. VertiPaq nén theo cột, cần đo cardinality/dictionary/relationship/model size trước kết luận hiệu năng. |
| 2. Fact | Chọn grain trước; ngoài numeric fact còn có factless fact. Không lặp shipping/invoice amount rồi SUM ở line grain. Lab SQLite shipping ba dòng cho 12 khi cộng mù, đúng theo order là 7. |
| 3. Dimension | Unique key cần được kiểm, SCD2 dùng surrogate version/hiệu lực. Dimension có thể lớn, không luôn ngắn hơn fact. Date table cần scope classic/calendar-based; không biến Mark as date table thành yêu cầu bất biến cho mọi time intelligence. |
| 4. Quan hệ | Hướng Single dim→fact là baseline, nhưng kiểm active path, missing key, cardinality và limited relationship. Không suy cứ vẽ 1:* là engine enforce nguồn không trùng hoặc tự giải quyết mọi filter. |
| 5. Filter | Phải nêu filter đang tồn tại, measure và quan hệ. `CALCULATE` filter cột thường thay filter cùng cột; `KEEPFILTERS` tạo giao. Tối ưu không được âm thầm đổi Blue∩Red rỗng thành Red có doanh thu. |
| 6. Hiệu năng | Tránh blanket “SUM nhanh, FILTER chậm” hoặc “star luôn gọn”. Bridge/Both có use case nhưng cần đường lọc rõ, RLS và non-additivity; hai 1:* hướng vào bridge chưa cho Customer lọc Account. |
| 7. Tổng kết | Giữ grain, dimension/relationship/Date như checklist bắt đầu; thêm key uniqueness, referential coverage, unit/currency, SCD2 as-of, measure totals và filter test matrix. |

Ba check chọn fact/key, baseline relation và lý do ưu tiên star trong options phù hợp mức giới thiệu. Check cuối/why không được dùng làm chứng minh benchmark hoặc khẳng định nén luôn tốt hơn với mọi dữ liệu.

## Bốn library

| Bài/phần | Phát hiện và đề sửa |
|---|---|
| star-schema-design: thành phần/denormalize | Khai báo grain đúng hướng; ví dụ ProductId AS ProductKey vẫn là business key được đổi tên, không tự là surrogate key. INNER JOIN category có thể bỏ product orphan, duplicate key có thể nhân dòng; cần quality gate. Không hứa denormalize luôn giảm model size. |
| star-schema-design: SCD/Unknown | Giữ as-of surrogate version; MERGE không tự thực hiện SCD2 đúng, cần khoảng hiệu lực nửa mở, không overlap/gap không hợp lệ, late-arriving facts/dim và retry. Unknown có chính sách cập nhật/đối soát, không gán rồi quên. Tái dùng sáu test data-eng thay viết lại giáo trình SCD2. |
| star-schema-design: quan hệ/bridge/Date | Bridge cần filter path, không chỉ hai 1:*; inclusive balance theo khách không additive qua joint account. Tách OrderDate/ShipDate và active relationship/USERELATIONSHIP; RLS có hạn chế cần kiểm riêng. Conformed dimension phải có compatible grain ở từng fact. |
| power-query-m-essentials: folding | Bỏ suy “View Native Query mờ ⇒ chắc chắn không fold” và “mọi bước sau ranh giới đều local” cho mọi connector/plan. Indicator có thể Unknown/Opaque/Might fold và không phải chuỗi cờ đơn giản; xem diagnostics/plan/source query. Đổi thứ tự bước chỉ khi bảo toàn semantics. |
| power-query-m-essentials: distinct/buffer | Microsoft nêu không bảo đảm duplicate nào được giữ. Sort + Buffer giúp predictability trong phạm vi được hỗ trợ, nhưng cần tie-break/version contract; buffer shallow, tốn RAM và có thể chậm/chặn folding. Không dạy cứ thêm Buffer là chọn latest an toàn mọi trường hợp. |
| power-query-m-essentials: merge/append/null/unpivot | Expand dimension trùng khóa nhân fact; Append khớp tên cột và thêm null cho cột thiếu. Fill-down có thể mang Country sang khách khác nếu không chia nhóm. Native M kiểm unpivot bỏ ô null; phải quyết định missing khác zero. Culture/parse lỗi và cell errors cần quarantine, không đổi mọi null thành 0. |
| dax-filter-context-calculate: context | Ví dụ calculated column phải chỉ rõ đặt trên Customer, quan hệ active và [Sales] measure; đặt trên fact cho kết quả khác. Context transition là chuyển context, không có nghĩa mỗi row context tự lọc mọi bảng. |
| dax-filter-context-calculate: CALCULATE/FILTER | Column filter và FILTER trên fact không tự tương đương. Với slicer Blue, FILTER trên visible Sales rồi tìm Red có thể rỗng; thay bằng filter Red không KEEPFILTERS có thể ghi đè Blue. Cần model/measure cụ thể và thử context trước benchmark. |
| dax-filter-context-calculate: hàm/biến | `SUMMARIZE` không “chỉ nhóm”: cú pháp cho phép named expression. ALL/REMOVEFILTERS/ALLEXCEPT/ALLSELECTED có phạm vi context cần ví dụ cụ thể; không coi ALLSELECTED chỉ là “mọi slicer ngoài visual” trong mọi nested iterator. VAR cố định ở context nơi khai báo, không tự tái tính sau đổi filter hoặc bảo đảm luôn nhanh hơn. |
| dax-filter-context-calculate: iterator/window/query | SUM chỉ nhận column, SUMX tính row expression đúng hướng. RANKX ties/blank/type/partition phải rõ; OFFSET theo tập đã chọn không luôn là tháng liền trước của lịch đầy đủ. DEFINE/EVALUATE là query scope; chưa thực thi DAX. |
| dax-filter-context-calculate: scalar/performance | SELECTEDVALUE trả alternate khi có zero hoặc nhiều giá trị, nên nhãn “Nhiều năm” cũng có thể xuất hiện khi không còn ngày nào. FE/SE là hướng phân tích cần Server Timings, không dùng nhãn đơn luồng/đa luồng để khẳng định mọi query chậm đều cần cùng một rewrite. |
| dax-time-intelligence: Date | Phải phân biệt classic date-column với calendar-based đang có tính năng riêng; Microsoft hiện nêu không cần Mark trong nhiều calendar-based scenario. Classic cần unique/no-null/coverage/contiguity và quan hệ đúng. Tắt auto date/time là thiết kế phù hợp model lớn, không quy luật mọi model. |
| dax-time-intelligence: YTD/PY/rolling | Kiểm dates vs calendar overload, locale năm tài chính, year boundary/leap day và ngày dữ liệu cuối. Rolling 3 tháng tính tới max selected date không mặc định ba tháng lịch đã chốt. Không coi mọi ngoài-range đều BLANK nếu measure có COALESCE/filter khác. |
| dax-time-intelligence: cú pháp chưa chắc | Chưa có DAX engine để xác nhận mẫu TOTALYTD truyền chuỗi năm tài chính ở vị trí thứ ba trong bài. Không kết luận sai chỉ dựa chữ ký có optional filter; khi sửa nên đưa mẫu rõ tham số/filter/locale và chạy đối chiếu ở engine thật. Đây là mục chưa xác minh, không đánh dấu đã chạy. |

Những đoạn về raw retention, grain, SCD2 và query chất lượng dùng lại bài/concept `data-eng`; phần riêng DP-600 cần tập trung model relationship/filter/context, Power Query engine và Fabric permissions/mode. Không thêm bài library lặp chỉ đổi tên nền tảng.

## Thực hành và giới hạn bằng chứng

**Power Query M thật:** PQTest **2.160.2**, Mashup engine **2.160.29.0**, executable Authenticode Valid/Microsoft Corporation, cài trong TEMP/cache riêng. 12 case literal-table đều đạt; `DataSourceAnalysis=[]`, credential path riêng trong fixture, không dùng credential store người dùng. Kiểm latest 12/tổng 19, expand dim duplicate tổng 31, anti trả missing, unpivot null còn một dòng, append theo tên/cột thiếu null, fill-down vượt customer vs grouped fill, culture số, cell error và all-null sum. [Receipt](practice/runtime-evidence/powerquery-native-check.json), [output nguyên bản](practice/runtime-evidence/powerquery-native-run.json).

Đây là thực thi M bằng engine Microsoft, **không** kiểm query folding của SQL/connector, Dataflow Gen2 destination/staging, incremental service hay Fabric capacity. Không dùng fixture không có nguồn để tuyên bố folding đạt.

**Dùng lại sáu test modeling data-eng:** SQLite source→order-line mart, grain/reconciliation, SCD2 boundary 07:59:59→08:00:00, NULL valid_to, rebuild không trùng, rollback publish và query thực trong bài. [Receipt/lệnh/hashes](practice/runtime-evidence/modeling-b2-reuse.json). Không sửa source data-eng.

**SQL reference cho dữ liệu cần kiểm DAX:** Blue total=7, giao Blue∩Red rỗng, thay bằng Red=20; joint-account C1=100/C2=300 nhưng portfolio distinct=300, không cộng customer totals thành 400; phí order=7 khác SUM line=12. [Receipt](practice/runtime-evidence/modeling-reference-check.json). Đây là tập dữ liệu/SQL kiểm kỳ vọng, **không phải chạy DAX hoặc engine relationship**. Kết luận DAX/bridge còn dựa tài liệu, phải xác minh model thật trước nghiệm thu.

## Bank, thẻ và trạng thái

[56 nhận xét thẻ](modeling-context-card-review.md). 26 câu được review ở lô này: prepare-3 Q2/Q8–Q12/Q15–Q18/Q22 và semantic-1 Q6–Q17/Q30–Q32. Các câu Direct Lake/monitoring trong semantic-1 ngoài danh sách được để lô tương ứng, không đếm là review xong.

Có [14 đề sửa](modeling-context-question-proposals.md), ba stem cần duyệt: semantic-1 Q11 (filter preserving), Q14 (classic Date requirement) và Q30 (thay câu lặp USERELATIONSHIP bằng grain/shipping). Prepare-3 Q2/Q12 có explanation đánh nhầm số lựa chọn; Q18 cần bỏ định luật “mọi bước sau đều local”. Chưa áp dụng sửa hoặc đổi difficulty.

Cộng lô trước: **5/8 learn, 35/57 step, 15 check, 10/22 library, 107/291 thẻ, 62/148 câu** có lần đọc/ghi nhận xét. Tổng 27 đề sửa/năm stem còn pending, không phải toàn bộ sửa đã được duyệt. Còn ba learn/22 step, 12 library và nội dung ngoài phạm vi; blueprint/path/mốc bậc, sửa kiến thức, kiểm trùng và nghiệm thu runtime vẫn chưa hoàn tất. Không seed/deploy.

## Nguồn chính và code riêng

13 trang Microsoft GET trực tiếp đều 200, lưu [thời điểm/hash](practice/runtime-evidence/modeling-context-official-sources.json). Nguồn trực tiếp: [Table.Distinct](https://learn.microsoft.com/en-us/powerquery-m/table-distinct), [Table.Buffer](https://learn.microsoft.com/en-us/powerquery-m/table-buffer), [folding indicators](https://learn.microsoft.com/en-us/power-query/step-folding-indicators), [star schema](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema), [many-to-many](https://learn.microsoft.com/en-us/power-bi/guidance/relationships-many-to-many), [CALCULATE](https://learn.microsoft.com/en-us/dax/calculate-function-dax), [KEEPFILTERS](https://learn.microsoft.com/en-us/dax/keepfilters-function-dax), [SUMMARIZE](https://learn.microsoft.com/en-us/dax/summarize-function-dax), [Date tables](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-date-tables). Status 200 không tự xác minh nội dung; các quan sát runtime ở trên có receipt riêng.

Không đề xuất thay code app/schema trong lô này. Các runner là dụng cụ reviewer; nếu sau duyệt đưa lab vào path thì cần hướng dẫn môi trường/giới hạn 1.000 dòng của SDK, dữ liệu mẫu, expected output và phần Fabric/DAX còn thiếu. Không tạo một engine DAX giả để hợp thức hóa kiểm tra.
