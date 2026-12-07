# Review 51 thẻ security/lifecycle — chưa sửa nguồn

Front giữ nguyên để đối chiếu ID; mọi hướng sửa dưới đây chưa áp dụng. [Phạm vi/nguồn/thực nghiệm](security-lifecycle-review.md).

## dp600-security-governance — 26 thẻ

| # | Front | Nhận xét |
|---|---|---|
| 1 | Ai thêm được Member vào workspace? | Giữ Admin/Member theo role matrix; group membership và quyền repo không được suy từ quyền workspace. |
| 2 | Quyền của Contributor | Giữ write/run; nói role tự cấp quyền gì, không phủ định mọi item-specific permission hay setting được admin ủy quyền. |
| 3 | Quyền của Viewer | Viewer tự nó không cấp ReadAll; user vẫn có thể có OneLake role/item grant riêng. Tránh tuyệt đối hóa không bao giờ đọc file. |
| 4 | Item permissions khi share một item | Giữ phân loại tùy item; kiểm combined grants và source path, không coi cùng tên quyền có mọi capability ở mọi item. |
| 5 | ReadData vs ReadAll trong lakehouse | Giữ SQL vs file. ReadData rộng có thể vượt thiết kế chỉ grant vài cột; role hẹp không tự thu hồi quyền rộng. |
| 6 | Build permission trên semantic model | Giữ report/Excel/XMLA nếu đủ điều kiện; không bypass RLS cho reader, trace/DMV có thể cần quyền khác. |
| 7 | RLS trong semantic model hoạt động thế nào? | Back dùng Region=UPN không hợp nghĩa nếu Region là EU; sửa ví dụ thành Email=UPN hoặc map user-region. Thêm unknown/multi-region test. |
| 8 | RLS trong semantic model áp dụng cho ai? | Giữ writer bypass. Tính mọi quyền writer qua nhóm/item, không chỉ nhãn workspace đang xem. |
| 9 | Test RLS ở đâu? | Giữ View as/Test as role nhưng thêm DirectQuery+SSO limitation và real Viewer test. Không nhận một màn hình role là kiểm mọi path. |
| 10 | Object-level security (OLS) | Giữ hidden metadata/denied query; claim UI theo phiên bản cần kiểm. Measure phụ thuộc hidden column có thể lỗi, cần test. |
| 11 | Column-level security trong semantic model | Giữ OLS khác T-SQL column GRANT; broad SELECT/ReadData cần xử lý trước, grant cột không tự deny. |
| 12 | RLS ở SQL analytics endpoint/Warehouse | Giữ predicate T-SQL không áp file; không đồng nhất filter predicate và block predicate trên Fabric. Chưa chạy T-SQL engine. |
| 13 | OneLake security (data access roles) | Cập nhật role/engine support và tổ hợp RLS/CLS; grant model không phủ định quyền rộng từ nguồn khác. |
| 14 | Nguyên tắc khi dùng RLS với Direct Lake | Fixed identity có điều kiện consumer không raw access; on SQL CLS/OLS denied khác fallback. Reuse lô storage. |
| 15 | Sensitivity label | Giữ phân loại/protected export có điều kiện; thêm protection access-control policy gắn label có thể hạn chế Fabric items hỗ trợ. |
| 16 | Label inheritance (downstream) | Phân biệt source inheritance, downstream creation/update và export; không mọi item/path/format đều tự inherit. |
| 17 | Ai áp được sensitivity label? | Edit + policy scope là nền; protected label usage rights/issuer và tenant policy có thể thêm điều kiện. |
| 18 | Endorsement: Promoted vs Certified vs Master data | Giữ ba mục đích; certifier còn cần quyền item/support scope, badge không tự kiểm chất lượng hoặc cấp access. |
| 19 | Mục đích của endorsement | Giữ discovery/trust signal; người sở hữu phải duy trì freshness/metric/ownership, không bảo đảm truth bằng badge. |
| 20 | Impact analysis | Giữ downstream assessment; quyền/support/lineage capture giới hạn completeness, cần catalog/query/client inventory bổ sung. |
| 21 | Lineage view | Giữ dependency map; không hứa tự nhận mọi dynamic SQL/external engine, phân biệt lineage metadata với runtime provenance. |
| 22 | Dynamic RLS với bảng security | Một user nhiều region không hợp scalar LOOKUPVALUE đơn giản; map bridge/relationship/filter set có test unknown và nhiều role. |
| 23 | Dynamic data masking vs CLS | Giữ mask không thành hard boundary; CLS denied query khác chỉ hidden UI, kiểm broader grants. |
| 24 | Private link và tenant-level controls | Network/auth controls khác data authorization; kiểm tenant/workspace rollout, workload và DNS/firewall. Chưa native Fabric network test. |
| 25 | Audit log của Fabric | Giữ audit activity; thêm operation coverage/latency/retention/quyền. Không khẳng định mọi row/file read luôn được log đầy đủ. |
| 26 | Row-level security trong lakehouse SQL endpoint khác semantic model RLS ở điểm gì? | Giữ khác query path; thêm OneLake security cho đa engine, DirectQuery effective identity và fallback có thể làm hai lớp tương tác. |

## dp600-lifecycle-devops — 25 thẻ

| # | Front | Nhận xét |
|---|---|---|
| 1 | Git integration trong Fabric hỗ trợ provider nào? | Provider cloud và Admin connect theo docs hiện hành; tách Enterprise cloud/server, tenant enable và repo rights. |
| 2 | Workspace Git sync hoạt động thế nào? | Giữ commit/update branch+folder; khác sync rows, cần supported item serialization và conflict handling. |
| 3 | Mô hình làm việc nhóm khuyến nghị với Git integration | Câu Dev/Test/Prod gắn branch chính qua pipeline dễ nhầm: pipeline không tự gắn Git branch cho mọi stage. Nêu branch-workspace và environment promotion riêng. |
| 4 | Power BI Project (PBIP) | Giữ text folder format; file nguồn có thể chứa sensitive expressions/parameters, không tự là backup data hoặc secret-safe. |
| 5 | TMDL là gì? | Giữ diff/merge thuận lợi; merge text thành công không chứng minh model compile/query đúng. |
| 6 | Deployment pipeline: số stage | 2–10 và chọn lúc tạo phù hợp process docs hiện hành; scope UI/version cần theo dõi. Không tự đổi dựa ảnh create form. |
| 7 | Deployment pipeline làm gì khi deploy? | Paired update giữ target identity, không ID bằng nhau giữa stages; existing compatible target có thể giữ rows/partitions. |
| 8 | Deployment rules | Giữ supported item/rule matrix; text M parameters cho on OneLake cần verify target binding chứ không chỉ deploy success. |
| 9 | Điều kiện để dùng deployment pipeline | Pipeline/workspace quyền tách; licensing/capacity/PPU và owner item có ngoại lệ. Mốc policy permission 28/02/2027 là tương lai khi review. |
| 10 | Deployment pipeline vs Git integration | Giữ phân biệt versioning/promotion; thêm rollback data khác rollback code. |
| 11 | Fabric REST API và CI/CD tự động | Giữ khả năng automation; endpoint support, scopes, identity, async operation/status và idempotency cần kiểm trước gọi thật. |
| 12 | XMLA endpoint | Protocol đọc/query/metadata write không là SQL DML row editor cho mọi mode. Cần quyền writer, endpoint mode và supported model. |
| 13 | XMLA read-only vs read-write | Bật read-write không cấp writer cho tất cả capacity users; Build/read vẫn RLS/OLS. |
| 14 | Thao tác chỉ làm được qua XMLA/công cụ ngoài | Từ chỉ quá tuyệt đối khi UI/TMDL/REST thay đổi. Liệt kê use case tool và phiên bản, không định nghĩa năng lực theo UI vĩnh viễn. |
| 15 | Tabular Editor dùng để làm gì? | Giữ TOM/model authoring/BPA; external tool có thể cần license/version/quyền khác, không tự nhận snippet chạy. |
| 16 | DAX Studio | Giữ query/plan/timing/model size; tracing/DMV không tự mở cho mọi Build user, cần kiểm permissions. |
| 17 | ALM Toolkit | Có thể giữ partitions với selective diff/config đúng, không mặc định mọi deploy của tool đều bảo toàn data. Schema phá vỡ cần reprocess. |
| 18 | Best Practice Analyzer (BPA) | Rule finding là tín hiệu, không chứng minh DAX correctness/RLS đầy đủ; pin rule set và review false positive. |
| 19 | Semantic Link và Semantic Link Labs | Giữ core vs extensions; nguồn labs API trong library mới là ý tưởng, chưa chạy sempy_labs trong Fabric. |
| 20 | Power BI template (.pbit) | Không chứa row data không có nghĩa không lộ query/parameter/metadata nhạy cảm; kiểm trước chia sẻ. |
| 21 | Power BI data source file (.pbids) | Giữ connection descriptor; không embed secret, người mở vẫn cần connector/credentials/quyền. |
| 22 | Branch out trong Git integration | Giữ feature branch/workspace isolation; nguồn data/connection phải tách riêng, không tự clone dữ liệu Prod. |
| 23 | Perform impact analysis trước khi đổi bảng | Giữ impact trước deploy; không bảo đảm mọi consumer thấy trong lineage, phối hợp contract/dependency tests. |
| 24 | Compare trong deployment pipeline | Giữ metadata comparison; không chứng minh data identical, credential/role membership/freshness hoặc tương đương DAX. |
| 25 | Điều gì KHÔNG được Git sync trong workspace? | Giữ rows/unsupported items; cần manifest hỗ trợ hiện hành, không xem unsupported item bị bỏ qua là backup đầy đủ. |
