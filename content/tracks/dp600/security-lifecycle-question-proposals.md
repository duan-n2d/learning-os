# 24 đề sửa Maintain — chưa áp dụng

Sáu stem cần duyệt old→new trước áp dụng. Còn 18 đề chỉ explanation; giữ type/difficulty. Duy nhất maintain-2 Q3 thay options để bỏ câu gần trùng impact analysis; giữ answer index 1. Không sửa bank YAML, không seed/migration/deploy.

## maintain-1 Q1

- Explanation đề xuất: “Trong các lựa chọn, Read + ReadData đáp ứng kết nối và đọc SQL endpoint mà không thêm ReadAll/write. Phải kiểm analyst không nhận broad file/write permission từ nhóm, item hoặc workspace khác; một grant hẹp không thu hồi quyền rộng đã có. Contributor, Member và Admin vượt nhu cầu. Nếu chỉ cần một tập bảng/cột, dùng Read cùng SQL GRANT chi tiết theo surface hỗ trợ thay vì mặc định ReadData cho toàn bộ.”

## maintain-1 Q2

- Explanation đề xuất: “Warehouse RLS dùng inline TVF và FILTER PREDICATE trong security policy cho đường T-SQL. Predicate phải ánh xạ identity với Region đúng ý nghĩa, không so mã vùng EU với UPN nếu không có mapping. Semantic-model RLS không bảo vệ đường T-SQL; sensitivity label hoặc protection access-control policy không thay row predicate này. Read không tự định nghĩa tập dòng mỗi user được thấy.”

## maintain-1 Q4

- Explanation đề xuất: “OLS trên cột phù hợp để giới hạn đối tượng và metadata cho consumer read-only trong semantic model. Phải kiểm query trực tiếp và các measure phụ thuộc cột, không chỉ field list, và không cấp writer permission cho nhóm cần bị hạn chế. Perspective là cách trình bày; RLS lọc dòng; DDM thay giá trị hiển thị trong SQL chứ không ẩn đối tượng model.”

## maintain-1 Q8

- Explanation đề xuất: “Với tính năng sensitivity labels được bật, quyền/policy phù hợp và đường tạo report được hỗ trợ, report mới có thể kế thừa label của semantic model theo creation inheritance. Không suy ra mọi item, update hoặc export đều inherit giống nhau; downstream/default/mandatory policies có phạm vi và điều kiện riêng. Không có cơ chế mặc định tự hạ xuống label thấp nhất.”

## maintain-1 Q9

- Explanation đề xuất: “Impact analysis/lineage là công cụ phù hợp để khảo sát các phụ thuộc hạ lưu được Fabric ghi nhận và người dùng có quyền xem. Cần bổ sung dependency tests và danh sách consumer ngoài hệ thống nếu muốn đánh giá đầy đủ, vì không bảo đảm mọi dynamic SQL hoặc external client đều xuất hiện. Monitoring hub theo dõi execution; Capacity Metrics theo dõi CU; Query Insights tập trung SQL workload.”

## maintain-1 Q13

- Explanation đề xuất: “Deployment rules đổi nguồn hoặc tham số theo stage cho các item/connector được hỗ trợ. Sau deploy cần kiểm actual bound workspace, item hoặc database, identity và refresh, không chỉ thấy trạng thái success. Label và Performance Analyzer không đổi kết nối; tạo bản sao thủ công không thay cơ chế promotion được quản lý.”

## maintain-1 Q14

- Explanation đề xuất: “ALM Toolkit hoặc Tabular Editor qua XMLA có thể triển khai metadata có chọn lọc và giữ partitions khi diff, deployment options và thay đổi schema tương thích. Tên tool không tự bảo đảm giữ mọi dữ liệu; full deploy hoặc breaking changes vẫn có thể yêu cầu reprocess. Cần backup metadata, review diff, XMLA read-write và quyền ghi; Dataflow/Copy không deploy tabular model.”

## maintain-1 Q15

- Explanation đề xuất: “Read-only endpoint trực tiếp ngăn write XMLA nên là nguyên nhân phù hợp nhất trong lựa chọn. Bật read-write là điều kiện cần, chưa đủ: user/identity vẫn cần writer permission, tenant/model support và khả năng truy cập. Import không tự cấm metadata deployment; Git không cần cho thao tác XMLA này. Không suy ra nhãn quyền writer từ endpoint mode.”

## maintain-1 Q17

- Stem đề xuất: “Refresh theo lịch của một semantic model Import thất bại lúc 2 giờ sáng. Người vận hành cần xem trạng thái và lỗi gần đây của nhiều item được Monitoring hub hỗ trợ và tài khoản có quyền truy cập. Nơi phù hợp nhất trong các lựa chọn?”
- Explanation đề xuất: “Monitoring hub tổng hợp các execution được hỗ trợ trong phạm vi người dùng có quyền và cho xem trạng thái/chi tiết lỗi. Không mặc nhiên thấy mọi hoạt động của toàn tenant. OneLake catalog chủ yếu hỗ trợ khám phá/governance; deployment compare xem khác biệt giữa stage; sensitivity label không phải execution monitor.”

## maintain-1 Q19

- Stem đề xuất: “Một báo cáo dùng Direct Lake on OneLake. Consumers chỉ được xem qua semantic model với quyền read-only và không được đọc raw data; SQL endpoint của lakehouse đã có RLS nhưng không được coi đó là lớp bảo vệ cho đường OneLake. Trong các lựa chọn, hướng cấu hình phù hợp nhất để giới hạn dữ liệu từng người?”
- Explanation đề xuất: “Cấu hình semantic-model RLS/OLS, fixed identity với quyền nguồn tối thiểu và query SSO tắt phù hợp yêu cầu consumers không được raw access. Cần kiểm quyền source khác, relationship và real Viewer, đồng thời xét OneLake security nếu có nhiều engine truy cập. Không dựa SQL RLS để bảo vệ mọi đường file; tài liệu có một số tương tác cần test tenant/mode cụ thể. Tắt RLS hoặc đổi mode rồi bỏ role không đáp ứng yêu cầu.”

## maintain-1 Q21

- Explanation đề xuất: “ReadAll là tên broad item permission được hỏi, cho đường OneLake/Spark theo loại item và support. Nó không phải cách duy nhất để có file access: workspace write role hoặc OneLake security role phù hợp cũng có thể cấp quyền. ReadData dành cho đường SQL; role hẹp không tự thu hồi broad grant. Luôn kiểm quyền hiệu lực từ mọi nguồn.”

## maintain-2 Q1

- Explanation đề xuất: “Trong các lựa chọn, chuyển workspace Power BI sang F64 trở lên hoặc Premium P capacity phù hợp mới đáp ứng điều kiện capacity cho người xem Free. Người xem vẫn cần quyền truy cập và các điều kiện license/service tương ứng; capacity không tự cấp access. Reserved chỉ đổi cách thanh toán, Direct Lake/label không thay ngưỡng capacity này. Kiểm quy định hiện hành trước lập ngân sách.”

## maintain-2 Q2

- Explanation đề xuất: “Quyền workspace và quyền repo/branch là hai lớp riêng; thiếu quyền ghi hoặc branch policy có thể làm commit thất bại dù đã kết nối workspace. Cần kiểm error, tenant setting và item được hỗ trợ. Không kết luận mọi vấn đề nhãn/policy đều không liên quan: Microsoft đã công bố thay đổi kiểm quyền item cho Git từ 28/02/2027, là tương lai so với ngày review 04/12/2026. Import hoặc SKU F2 không tự giải thích lỗi ghi branch.”

## maintain-2 Q3

- Lý do: bỏ câu gần trùng maintain-1 Q9 về chọn impact analysis; chuyển sang chẩn đoán quyền cộng dồn.
- Stem đề xuất: “Analyst đã có Read và ReadAll trên một lakehouse. Admin thêm một OneLake security role chỉ cho đọc hai thư mục Files rồi muốn analyst không đọc được các thư mục còn lại. Không có yêu cầu giữ broad access. Hành động phù hợp nhất?”
- Options đề xuất: ["Giữ ReadAll và thêm SQL RLS ở endpoint", "Thu hồi broad ReadAll và mọi quyền rộng khác, giữ quyền tối thiểu cùng role hai thư mục rồi kiểm bằng identity analyst", "Gắn endorsement Certified cho hai thư mục", "Chỉ ẩn các thư mục khác trong report"]
- Explanation đề xuất: “OneLake security dùng grant model; role hẹp không tự phủ định broad ReadAll đã cấp. Cần kiểm và thu hồi quyền rộng từ item, workspace hoặc group nếu muốn chỉ còn hai thư mục, giữ quyền tối thiểu cần cho đường đọc, rồi thực hiện positive/negative test bằng analyst. SQL RLS, endorsement hoặc report field visibility không chặn đường OneLake file đã được cấp quyền.”

## maintain-2 Q6

- Explanation đề xuất: “Sensitivity label có file protection có thể được áp cho supported Power BI export sang Excel theo policy/quyền hỗ trợ. Phải kiểm định dạng, đường export, label thực trên file và recipient usage rights; không suy từ Excel sang mọi CSV/API/export path. Endorsement là tín hiệu discovery, DDM không tự mã hóa file export, workspace identity là danh tính truy cập workload nguồn.”

## maintain-2 Q7

- Explanation đề xuất: “Trusted workspace access kết hợp purchased Fabric F capacity, workspace identity, resource instance rule và quyền dữ liệu ADLS cần thiết cho principal thực thi. Trial hiện không hỗ trợ TWA theo docs. Network trust không tự cấp data-plane access và không đồng nghĩa private endpoint. Mở toàn bộ Azure IP hoặc lưu account key không đáp ứng yêu cầu giới hạn workspace/không lưu secret.”

## maintain-2 Q8

- Stem đề xuất: “Một semantic model Import vừa được deployment pipeline tạo lần đầu ở stage Test. Report mở được nhưng chưa có dữ liệu. Kiểm tra và thao tác tiếp theo phù hợp nhất trong các lựa chọn?”
- Explanation đề xuất: “First deployment tạo định nghĩa model ở target, không mang rows Import từ Dev. Cần kiểm nguồn target bằng rule/parameter, credentials/identity và quyền rồi refresh Test để nạp dữ liệu. Không mở report cho người dùng trước khi xác minh freshness/RLS. Existing compatible target có thể giữ data/partitions ở các lần deploy sau; không phải mọi deployment đều xóa rows.”

## maintain-2 Q10

- Explanation đề xuất: “Direct Lake on OneLake dùng text M parameters và parameter rules để thay source location theo stage, vì deployment data-source rules không hỗ trợ mode này. Sau deploy phải đọc lại parameter/bound item ID, kiểm owner/effective identity và framing thành công ở target. Sửa tay lặp lại dễ lệch; tắt Direct Lake thay đổi kiến trúc chứ không xử lý source mapping có kiểm soát.”

## maintain-2 Q12

- Explanation đề xuất: “Monitoring hub hỗ trợ khảo sát execution và thời lượng trong phạm vi quyền; workspace monitoring/log query phù hợp khi cần truy vấn định kỳ. Phải enable đúng telemetry, kiểm supported item, retention và khoảng thời gian trước khi kết luận không có slow runs. Deployment history là promotion metadata, không thay execution history của data pipeline.”

## maintain-2 Q13

- Explanation đề xuất: “Purview audit là nguồn phù hợp để điều tra các Fabric activity được hỗ trợ như access/share/export. Phải kiểm operation coverage, user identity, latency, retention và quyền audit; không tự chứng minh mỗi row/file read của mọi engine đều có một event đầy đủ. Capacity Metrics đo tài nguyên, Query Insights chỉ cung cấp một phần SQL telemetry, deployment rules không là audit log.”

## maintain-2 Q14

- Explanation đề xuất: “Workspace role grants qua nhiều nhóm cộng dồn theo mức quyền cao nhất; service principal có thể được gán role cho các thao tác được hỗ trợ. Viewer tự nó không cấp ReadAll, nhưng user có thể nhận quyền file qua item hoặc OneLake role riêng. Thêm Viewer không làm mất Contributor đang có; Contributor không có quyền thêm Admin chỉ từ role đó.”

## maintain-2 Q15

- Explanation đề xuất: “Managed connections hoặc Key Vault giúp quản lý secret thay vì ghi trực tiếp trong source. Dataflow dùng connection/authentication được connector hỗ trợ; notebookutils.credentials là API cho notebook, không gọi nguyên xi trong Dataflow M. Identity còn cần quyền dùng connection hoặc lấy secret; không in secret vào log/output. Lưu password trong biến notebook text không phải secret management.”

## maintain-2 Q16

- Stem đề xuất: “Tổ chức muốn người dùng trong phạm vi policy có label mặc định cho nội dung Fabric mới, không để nội dung thuộc diện bắt buộc ở trạng thái không nhãn, và phải ghi lý do khi hạ label theo policy. Tổ hợp cấu hình phù hợp nhất trong các lựa chọn?”
- Explanation đề xuất: “Default label cung cấp mặc định, mandatory label yêu cầu không bỏ trống và downgrade justification yêu cầu giải trình khi giảm độ nhạy theo policy. Đây là các cấu hình riêng trong Purview, không có nghĩa default là hard minimum không bao giờ đổi được. Domain-level default có phạm vi và quy tắc override riêng, không thay ba yêu cầu này; endorsement, identity và deployment rule không thực hiện chúng.”

## maintain-2 Q17

- Stem đề xuất: “Một mirrored Azure SQL Database item đang replicate dữ liệu nguồn vào OneLake. Admin cần phân biệt chi phí replication, lưu trữ và truy vấn trong Fabric. Khẳng định nào phù hợp mô hình tính phí hiện hành?”
- Explanation đề xuất: “Theo FAQ Azure SQL mirroring hiện hành, Fabric compute cho replication vào OneLake miễn phí; storage miễn phí trong capacity-based allowance, còn query workload có chi phí theo cơ chế tương ứng. Đây là mirrored database item, không phải lakehouse được mirror. Cần kiểm allowance/điều kiện và chi phí phía source khi dự toán; không suy ra toàn hệ thống hoặc mọi query đều miễn phí.”
