# Review 51 thẻ OneLake và pipeline/notebook — chưa sửa nguồn

Ngày 2026-12-04. Số thứ tự theo source hiện tại. Receipt lưu mỗi front/back/example/ID/hash cùng nhận xét dưới đây; giữ nguyên ID. Đây là lần đọc có phát hiện, không phải 51 thẻ đã được sửa/nghiệm thu. Phân biệt ví dụ kỹ thuật ổn định với thông số/tên UI/giá/license cần ghi ngày kiểm.

## dp600-onelake-workspaces — 26 thẻ

| # | Front | Nhận xét |
|---|---|---|
| 1 | OneLake là gì? | Sửa “mọi dữ liệu Delta”: namespace chung vẫn chứa Files nhiều format và external data; không gộp storage API compatibility thành hỗ trợ đủ mọi ADLS API. |
| 2 | Mỗi tenant Fabric có bao nhiêu OneLake? | Một namespace logic đúng; item/region/ACL không đồng nghĩa một thư mục vật lý hoặc mọi user đọc được. Thẻ 1 định nghĩa, thẻ này chỉ nên giữ nếu kiểm ranh giới tenant thay vì hỏi lại một ý. |
| 3 | Đường dẫn ABFS của một lakehouse trong OneLake | Ví dụ tên workspace/item đúng mô hình, cần escaping/naming và schema-enabled Tables path thực tế. GUID/name không thay tùy tiện từng đoạn mà không theo API. |
| 4 | Shortcut trong OneLake là gì? | Tham chiếu không phải ingest copy độc lập, nhưng external cache có thể lưu bản local. Không hứa storage cost bằng 0. |
| 5 | Shortcut trong Tables của lakehouse phải trỏ tới thứ gì để thành bảng? | Giới hạn ordinary Delta shortcut; Tables/schema shortcut/format được hỗ trợ có thêm đường discovery. `_delta_log` là dấu hiệu Delta, không biến mọi thư mục Parquet thành bảng. |
| 6 | Xóa shortcut có xóa dữ liệu gốc không? | Giữ phân biệt link/data-through-link; thao tác bên trong phụ thuộc target/quyền, không chỉ nói internal luôn được ghi/xóa. |
| 7 | Shortcut nội bộ OneLake kiểm tra quyền theo danh tính nào? | Bổ sung ngoại lệ T-SQL Delegated identity/Direct Lake over SQL; direct OneLake user identity khác item owner delegated. Không hứa mọi request đều passthrough user. |
| 8 | Tên các loại capacity SKU của Fabric | Đặt ngày kiểm; F pay-as-you-go tính theo giây (tối thiểu một phút theo tài liệu), không đơn giản theo giờ. P purchase/retirement theo eligibility; Trial không mặc định một SKU. |
| 9 | F64 có ý nghĩa đặc biệt gì về licensing? | Viewer free còn cần quyền/capacity phù hợp cho nội dung; không suy author hoặc mọi embedded scenario cùng quy tắc. |
| 10 | Để tạo và chia sẻ nội dung Power BI trong workspace thuộc F SKU nhỏ hơn F64, cần license gì? | Giữ Power BI author/viewer khác Fabric non-Power-BI author. Cần nêu chia sẻ bình thường trong tổ chức, không quy cho app-owns-data embedding. |
| 11 | Workspace là gì trong Fabric? | Giữ container/capacity binding ở một thời điểm; thêm workspace types/shared/PPU khác Fabric capacity cho Lakehouse/Notebook. |
| 12 | Workspace role nào có thể kết nối workspace với Git repo? | Cần đối chiếu quyền Git/provider/tenant trước thao tác; không coi Admin đủ nếu thiếu repository credentials/permission. Chưa kiểm Git UI trong lô này. |
| 13 | Các workspace role của Fabric | Giữ bốn role, tránh “Viewer chỉ xem” thay thế bảng quyền item/build/data path. Quyền bổ sung qua share/item/security có thể khác nhãn role. |
| 14 | Đổi capacity của workspace có ảnh hưởng item không? | Không hứa chỉ đổi tài nguyên: kiểm support/region/migration/runtime/availability/license. Workspace ACL không tự thay nhưng trải nghiệm/capability có thể chịu tác động. |
| 15 | Home region của tenant và Multi-Geo | Giữ logic region theo capacity/workspace; OneLake logic duy nhất không đồng nghĩa một physical region. DR replica không tự là cùng region hoặc point-in-time consistent. |
| 16 | Domain trong Fabric (data mesh) là gì? | Domain nhóm workspace để quản trị; không tự là security boundary hoặc mọi setting đều được delegate. Cần link quyền domain cụ thể khi sửa bài. |
| 17 | OneLake catalog dùng để làm gì? | Vai trò discover/govern hợp lý; tab/tên UI thay đổi, cần hình hoặc link theo phiên bản. Không suy tìm thấy item là được đọc data. |
| 18 | Real-Time hub là gì? | Giữ discover/connect luồng theo quyền; không hứa mọi stream của tenant lộ cho mọi user hoặc hub thay Eventstream/Eventhouse. |
| 19 | Fabric trial capacity | Cần sửa sự thật: trang trial hiện nêu F4 hoặc F64, 60 ngày và một số tính năng không hỗ trợ. Không gọi đầy đủ/F64 cố định; trang licenses còn bảng Trial 64 nên dùng trang trial và kiểm actual capacity. |
| 20 | OneLake file explorer cho Windows | Không đồng nhất với đồng bộ OneDrive đầy đủ mọi item/metadata. Cần xác minh thao tác file được hỗ trợ, credentials và conflict/deletion trước đưa thành lab. |
| 21 | Workspace identity là gì? | Giữ Entra identity theo workspace; không suy tạo identity tự cấp quyền nguồn. Secretless tới nguồn hỗ trợ vẫn cần role, tenant và connection configuration. |
| 22 | Trusted workspace access | Cần paid-supported capacity/network/source rules; trial hiện không hỗ trợ theo trang trial. Không coi có identity là vượt được mọi firewall. Chưa gọi ADLS thật. |
| 23 | Mục đích của Capacity Unit (CU) và smoothing | Là mô hình accounting/throttling theo loại operation; không hứa smoothing loại mọi throttle. Thông số 5 phút/24 giờ cần nguồn capacity riêng khi review monitoring, chưa benchmark. |
| 24 | Dữ liệu OneLake bị xóa có khôi phục được không? | Soft-delete file khác item/workspace retention và table history. Mốc 7 ngày cần đối chiếu chính sách đúng loại trước dạy như bảo đảm recovery; chưa thực nghiệm undelete. |
| 25 | Khác biệt giữa Tables và Files trong lakehouse | Giữ discovery Tables vs file tự do; Tables còn shortcut/schema, không chỉ managed physical table. SQL visibility/refresh metadata có điều kiện, không tức thì. |
| 26 | Item nào KHÔNG lưu dữ liệu native vào OneLake dạng Delta mà cần bật thêm tùy chọn? | Eventhouse native/OneLake availability là ví dụ đúng, nhưng câu hỏi dễ suy chỉ Eventhouse là ngoại lệ duy nhất. Notebook/report/semantic model artifact cũng không phải mọi item native Delta. |

## dp600-pipelines-notebooks — 25 thẻ

| # | Front | Nhận xét |
|---|---|---|
| 1 | Data pipeline trong Fabric dùng để làm gì? | Giữ orchestration; thêm điều kiện chạy/timeout/retry và status của child item. Pipeline không tự transaction giữa mọi activity. |
| 2 | Copy activity vs Copy job | Giữ activity trong pipeline vs item riêng. Khả năng incremental/replication/source hỗ trợ thay đổi theo feature; không coi Copy activity không thể incremental. |
| 3 | Activity điều khiển luồng phổ biến | Danh sách là ví dụ, không phải tất cả activity đều available với mọi môi trường. Cần giải thích dependency/error branch trước dùng vào project. |
| 4 | Lookup activity dùng để làm gì? | Phân biệt first-row vs array output, giới hạn số dòng/kích thước. Không đưa cả bảng rất lớn làm config array mặc định. |
| 5 | Mẫu metadata-driven pipeline | `@item()` cần đúng context ForEach và thuộc tính config; cân concurrency/idempotency/credentials trước copy nhiều bảng. |
| 6 | Pipeline parameters và expression | Giữ biểu thức, bổ sung kiểu/default và phân biệt parameter bất biến với variable. Không interpolate secret vào log/dynamic SQL. |
| 7 | Trigger của pipeline | Giữ schedule/event/manual/API; event type/source/permissions/routing qua Activator cần cấu hình. Không hứa file mới bất kỳ đều tự kích hoạt. |
| 8 | Mirroring là gì? | Replica near-real-time khác zero copy; nguồn/schema/lag/security còn giới hạn. “Không cần ETL” là ít tự xây ingestion, không có nghĩa bỏ modeling/DQ. |
| 9 | Lưu trữ và chi phí compute của mirroring | Quy tắc miễn phí chỉ trong điều kiện purchased capacity/giới hạn hỗ trợ, không áp mù vào trial. Query/egress/nguồn và vượt quota có thể có phí; chưa tính bill thực. |
| 10 | Mirroring khác Copy activity thế nào? | Giữ điểm khác ingestion liên tục vs orchestrated copy, nhưng Copy job/CDC capabilities làm ranh giới không tuyệt đối. Mirroring không tự xử lý mọi schema change mà không hạn chế. |
| 11 | Shortcut vs ingest bằng Copy | Sửa “luôn mới”: cache/metadata/engine framing và nguồn gây độ trễ. Copy cũng không tự cô lập mọi cost/performance nếu job thiếu capacity. |
| 12 | Notebook trong Fabric hỗ trợ ngôn ngữ nào? | Giữ Spark-language examples, phân biệt Python không Spark; magic/runtime support theo notebook type. Không suy mọi thư viện trên máy local có sẵn trong Fabric. |
| 13 | Starter pool trong Fabric Spark | “Vài giây”, node mặc định và custom chậm hơn phải là quan sát/cấu hình có ngày, không cam kết SLA. Chưa chạy Fabric pool. |
| 14 | High concurrency mode | Cần cùng single-user boundary, default lakehouse config và Spark settings; không chỉ cùng user. Shared session có isolated REPL nhưng vẫn chia tài nguyên. |
| 15 | Đọc bảng lakehouse mặc định bằng PySpark | Tên schema/bảng cần tồn tại đúng lakehouse/catalog; default binding không tự cấp quyền. Local Spark lab không xác minh resolver `silver.orders` trong Fabric. |
| 16 | Ghi DataFrame thành bảng Delta | Mode phải theo full snapshot/incremental/range và schema contract; overwrite không tự là safe publish. Chưa chạy Delta writer. |
| 17 | notebookutils (mssparkutils) dùng để làm gì? | Namespace mới đúng hướng; run/credentials/context API theo runtime/support. Không in secret/token ra notebook; local Python không có Fabric utilities. |
| 18 | Truyền tham số vào notebook từ pipeline | Parameter cell/name/type/default phải khớp; chưa kiểm service activity. Giá trị load_date cần validation/timezone/range thay vì nhận tùy ý. |
| 19 | Environment trong Fabric | Giữ package/config reusable; pin/version/publish và compatibility của runtime cần rõ. Không thay dependency đang chạy mà coi mọi session tự cập nhật an toàn. |
| 20 | Spark job definition | Giữ artifact submit khác cell UI; schedule/invocation/identity/runtime còn cần cấu hình và monitoring. |
| 21 | Chạy nhiều notebook song song | runMultiple/DAG hoặc pipeline parallel có budget/dependencies/retry, không vô hạn concurrency. Side effect nhiều notebook cần idempotent và commit contract. |
| 22 | Lỗi thường gặp khi đọc file CSV bằng PySpark | Tách header khỏi inferSchema: header đổi tên cột/dòng đầu, inference đổi kiểu. Lab numeric CSV xác nhận hai tùy chọn độc lập; schema tường minh vẫn phải kiểm reject/parse. |
| 23 | Dùng pandas với dữ liệu lớn trong notebook có vấn đề gì? | Giữ driver memory risk; “đã aggregate” không đồng nghĩa nhỏ. Kiểm số dòng/kích thước trước collect/toPandas. |
| 24 | Activator (Data Activator) liên quan pipeline thế nào? | Tên/action/source/permission phụ thuộc tính năng đang hỗ trợ. Cần kiểm action cụ thể khi viết lab, chưa chạy mail/Teams hoặc gửi thông báo thật. |
| 25 | Giám sát chạy pipeline và notebook ở đâu? | Monitoring/run detail đúng hướng, cần log input/output/reject/freshness/cost và retention; trạng thái Succeeded không chứng minh dữ liệu đúng. |

Nguồn chính và lab nằm ở [báo cáo lô](foundation-ingestion-review.md). Những mục ghi “cần đối chiếu/chưa kiểm service” không được đánh dấu factual/runtime verified. Các thẻ 1/2 OneLake và 4/5 Lookup cần tách mục tiêu trong bản sửa để tránh chỉ lặp định nghĩa; chưa xóa/gộp thẻ hoặc đổi front.
