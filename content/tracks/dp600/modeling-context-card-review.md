# Review 56 thẻ Power Query và semantic model — chưa sửa nguồn

Ngày 2026-12-04. Số thứ tự theo source. Mỗi dòng có front/ID/source row/hash trong receipt. Đây là lần đọc có phát hiện, không phải thẻ đã sửa hoặc tính năng Fabric được chạy thật. Những phần storage-mode/Direct Lake còn cần đối chiếu sâu ở lô Direct Lake sau.

## dp600-dataflows-powerquery — 27 thẻ

| # | Front | Nhận xét |
|---|---|---|
| 1 | Dataflow Gen2 là gì? | Giữ Power Query low-code/destination; lịch/runtime/credential và quyền là prerequisites, không tự là pipeline transaction. |
| 2 | Khác biệt chính giữa Dataflow Gen1 và Gen2 | Không thu hẹp Gen1 chỉ một storage path trong mọi cấu hình; Gen2 CI/CD/destination cần loại item/version. Cần so theo tính năng đang hỗ trợ, chưa chạy service. |
| 3 | Data destination của Dataflow Gen2 gồm những gì? | Danh sách connector/preview và mode theo đích rất động, chưa kiểm từng đích trong lô này. Không gán Append/Replace đồng nhất mọi destination. |
| 4 | Update method Append vs Replace của destination | Replace phù hợp full snapshot; incremental subset replace có thể mất lịch sử. Append không mặc nhiên chỉ dòng mới và không tự dedup; atomicity/error phụ thuộc destination. |
| 5 | Staging trong Dataflow Gen2 | Không bảo đảm luôn dùng SQL thay mashup hoặc luôn nhanh. Kiểm folding/engine/destination và resource; native M literal không kiểm staging. |
| 6 | Query folding | Giữ offload về nguồn nhưng không phải luôn một SQL statement; có partial/full/no folding, optimization tùy connector. |
| 7 | Bước nào thường làm mất query folding? | Bỏ hứa toàn bộ bước sau đều local trong mọi plan; reorder/indicator không tuyến tính. Phân biệt nguồn không hỗ trợ với transformation không fold. |
| 8 | Cách kiểm tra bước có fold không trong Power Query? | View Native Query mờ không là bộ chứng minh chung cho mọi connector. Dùng indicator/plan/diagnostics/source query và các trạng thái inconclusive. |
| 9 | Cấu trúc cơ bản của một query M | Let/in đúng hướng nhưng biểu thức lazy/dependency, không bắt engine thực thi tuần tự từng dòng văn bản. `in` trả biểu thức được chỉ định, không bắt buộc tên bước cuối. |
| 10 | Merge queries trong Power Query | NestedJoin tạo cột bảng; expand có thể nhân dòng khi dimension nhiều match. Native M đã kiểm total 19→31, cần key/grain gate. |
| 11 | Append queries | Khớp tên, không vị trí; cột thiếu thành null, type/schema cần đối chiếu. Không tự loại duplicate. Native M kiểm hai input đảo thứ tự cột. |
| 12 | Left anti join dùng để làm gì? | Giữ hướng trái không khớp phải; null/key normalization/collation cần contract. Native M fixture trả customer missing. |
| 13 | Xóa dòng trùng trong M | Sửa “giữ dòng đầu tiên” thành không có bảo đảm chung theo Microsoft. Sort/buffer và version/tie-break phải rõ; group latest cũng cần kiểm timestamp/tie. |
| 14 | Thay giá trị null | Null không đồng nghĩa zero hoặc carry-forward hợp lệ. Fill-down phải theo thứ tự và entity boundary; native M cho C2 nhận nhầm VN từ C1 nếu không nhóm. |
| 15 | Đổi kiểu dữ liệu cột trong M | Nêu culture, precision và cell error; `type number` không tự là tiền tệ decimal chính xác. Native M parse en-US 1,200.50 và bắt một cell lỗi. |
| 16 | Unpivot Other Columns | Chỉ rõ key được giữ và cột còn lại; unpivot có thể bỏ ô null như fixture, cần phân biệt missing/zero và đối soát grain. |
| 17 | Group By trong Power Query | Table.Group không cam kết row order của output; key/comparer/aggregation/null behavior cần rõ. List.Sum toàn null trong fixture trả null, không mặc định 0. |
| 18 | Parameter trong Dataflow Gen2 | Public-parameter mode có prerequisites/type/default/CI-CD; chưa chạy pipeline→Dataflow service. Không log secret qua parameter. |
| 19 | Dataflow Gen2 với Git và CI/CD | Đúng hướng item hỗ trợ nhưng cần kiểm loại/version/destination connections; Git file không tự mang secrets/runtime data. |
| 20 | Fast Copy trong Dataflow Gen2 | Có nguồn/transform/destination constraints; không hứa bật là nhanh hơn mọi query. Cần đo đúng input/output và throughput. |
| 21 | Khi nào chọn Dataflow Gen2 thay vì notebook? | Giữ kỹ năng/logic nhưng không hard-code quy mô: cả hai có thể xử lý lớn tùy cấu hình. Giải thích connector/folding/control/budget. |
| 22 | Column profiling trong Power Query | Sample 1.000 dòng không chứng minh toàn bộ dữ liệu sạch; full dataset vẫn cần rule/quarantine/semantic checks và có cost. Chưa kiểm UI profiling. |
| 23 | Hàm M tạo cột mới có điều kiện | If/then/else đúng; amount null/error/type cần policy, không để điều kiện numeric nhận text rồi mới xử lý. |
| 24 | Table.Buffer dùng để làm gì và rủi ro? | Buffer shallow, không force toàn bộ nested table/list và không tự nhanh hơn; có thể tăng I/O/RAM, ngăn downstream folding. |
| 25 | Native query/SQL của nguồn tùy chỉnh và folding | EnableFolding chỉ với connector/query hỗ trợ; không biến native SQL bất kỳ thành foldable. Cần query plan/diagnostics thật. |
| 26 | Incremental refresh trong Dataflow Gen2 | Không chỉ dữ liệu mới: update/delete/late/backfill cần policy, range boundary và destination support. Không lấy Power BI model incremental refresh làm cùng cơ chế. |
| 27 | Dataflow Gen2 có thể dùng làm nguồn cho gì? | Đọc destination khác gọi dataflow connector; kiểm dataflow type/availability/permissions. Success refresh không tự chứng minh downstream đã thấy đúng version. |

## dp600-semantic-model-design — 29 thẻ

| # | Front | Nhận xét |
|---|---|---|
| 1 | Star schema trong semantic model | Giữ baseline; fact có thể factless, performance là mục tiêu cần đo. Không dùng hình sao thay kiểm grain/keys/paths. |
| 2 | Grain của fact table | Giữ một dòng đại diện gì; phân biệt line/header và additive/semi-additive. Lab shipping line 12 khác order 7. |
| 3 | Role-playing dimension | Inactive/USERELATIONSHIP hoặc bản sao đều có mục tiêu; RLS/filter-path và yêu cầu lọc đồng thời cần xem trước chọn. Không mặc định một Date phù hợp mọi report. |
| 4 | Import mode | Bỏ “nhanh nhất/đầy đủ mọi tính năng” vô điều kiện. Có cache/refresh/memory/dung lượng/feature theo model và capacity; cần benchmark. |
| 5 | DirectQuery mode | Sửa “luôn mới/không lưu dữ liệu”: caching/query reduction/visual refresh/source isolation ảnh hưởng freshness, model vẫn có metadata/cache. Sẽ đối chiếu sâu ở lô storage mode. |
| 6 | Dual storage mode | Giữ chọn cache/query theo context, kiểm source group/relationships và query plan; không tự tối ưu mọi join với fact DirectQuery. |
| 7 | Direct Lake mode | Tránh no-copy tuyệt đối: dữ liệu cột được nạp RAM, framing khác Import refresh. Guardrails/security/mode sẽ review riêng. |
| 8 | Framing trong Direct Lake | Metadata operation khác data load; “rất nhanh” không SLA, cross-table publication/schema/security cần kiểm. |
| 9 | Direct Lake on OneLake vs on SQL endpoint: fallback | Hướng phân biệt quan trọng; cụ thể guardrail nào gây query/refresh error và mode/version phải đối chiếu ở bài Direct Lake, chưa xác minh runtime. |
| 10 | Thuộc tính DirectLakeBehavior | Giữ phạm vi on-SQL; không gán property behavior giống hệt on-OneLake. Chưa chạy mode switch. |
| 11 | Direct Lake on OneLake hỗ trợ composite model không? | Cần mode/authoring surface/support matrix có ngày; chưa kiểm XMLA/web modeling trong lô này. |
| 12 | Direct Lake yêu cầu license nào? | Capacity cần thêm tenant/feature/region/security/item conditions; Pro/PPU riêng không tạo Fabric capacity. Không suy F64 là tối thiểu mọi Direct Lake. |
| 13 | Direct Lake không hỗ trợ kiểu cột nào? | Cần kiểm theo mode và semantic type/underlying Delta type, không gộp tất cả GUID/binary/complex bằng một luật không version. Để lô Direct Lake quyết định đề sửa. |
| 14 | Quan hệ many-to-many trong model | Bridge cần filter path và non-additivity, không chỉ thêm hai 1:*. SQL reference và Microsoft guidance nêu trường hợp joint account. |
| 15 | Cross-filter direction Both | Có use case nhưng không bật mọi quan hệ/đường RLS. Cần kiểm ambiguity, performance, security propagation và scoped measure alternative. |
| 16 | Active vs inactive relationship | Nêu đường lan filter và USERELATIONSHIP theo measure; không suy inactive không có metadata/tác động nào hoặc áp được trong mọi RLS scenario. |
| 17 | Composite model | Supported combination tùy storage-mode/type/version; cross-source limited relationship không chỉ tên yếu chung chung. Không suy mọi model chứa tất cả mode cùng lúc đều hợp lệ. |
| 18 | Large semantic model storage format | Không là vô hạn; vẫn có memory/upload/refresh/capacity constraints. Partition/XMLA không chỉ do bật một format; review lifecycle/performance sau. |
| 19 | Calculation group | Giữ tránh nhân bản time measures; explicit measure/type/format/precedence và interactions cần ví dụ. Không biến SELECTEDMEASURE thành tên measure dạng text. |
| 20 | Dynamic format string cho measure/calculation item | Giữ kiểu số thay FORMAT text; syntax/localization/visual support phải kiểm. Không coi format thay đổi phép tính hoặc currency conversion. |
| 21 | Field parameter | Chọn fields/measure cho visual khác calculation group sửa logic; có limitations theo connection/visual, chưa chạy UI. |
| 22 | Hierarchy | Model hierarchy và Excel MDX support theo mode cần ngày kiểm; không lẫn date hierarchy do auto date/time với hierarchy explicit. |
| 23 | Incremental refresh | Không chỉ refresh gần nhất: archive/refresh windows, detect change/delete/late data và hybrid support cần cấu hình. Chưa chạy service refresh. |
| 24 | Yêu cầu để cấu hình incremental refresh | Giữ datetime RangeStart>=/RangeEnd< để không trùng boundary; folding tốt nhưng native/file strategies có ngoại lệ. Không hứa không fold luôn đọc full dữ liệu trong mọi nguồn. |
| 25 | User-defined aggregations | Cần mapping, grain/data types/relationships/security để hit agg. Không hứa mọi cấp cao đều tự hit, kiểm query plan. |
| 26 | Automatic aggregations | Có training/query history/settings/capacity/source limitations, không bật model là tự tạo tối ưu ngay. |
| 27 | Date table đánh dấu (mark as date table) | Thêm scope classic vs calendar-based; Mark không bắt buộc chung cho mọi calendar-based case. Unique/no-null/coverage và quan hệ đúng vẫn cần theo kỹ thuật. |
| 28 | Ẩn cột khóa và dùng display folder | Đây là usability, không là security boundary. Hidden column vẫn có thể được truy vấn nếu người dùng có quyền. |
| 29 | Shared semantic model | Shared không tự bảo đảm một business truth; cần owner/version/metric/security/governance, Build permission và client behavior. |

Các thẻ storage mode được đọc/ghi phát hiện nhưng chưa nghiệm thu. Receipt không dùng native M để xác nhận DAX, Direct Lake, RLS hoặc model refresh. Không đổi front/back/example/ID trong lô này.
