# Review bảo mật và vòng đời DP-600 — 2026-12-04

Đã đọc hai learn còn lại (15 step, 6 check), năm library, hai deck/51 thẻ và hai bank Maintain/39 câu. Chỉ ghi phát hiện và đề sửa, không thay YAML/library nguồn. Cộng dồn lần đọc không đồng nghĩa đã sửa hoặc nghiệm thu toàn track; blueprint và các quyết định ID còn pending.

## Từng bước learn: rls-ols-security

| # | Bước | Nhận xét và bổ sung cần làm |
|---|---|---|
| 1 | Một dữ liệu, nhiều đường vào | Giữ sơ đồ ba đường; thêm bảng kiểm identity thực thi ở từng đường. Không suy từ report Viewer sang nguồn không có quyền khác. Test bằng tài khoản thực tế có cả group membership. |
| 2 | SQL: security policy, CLS và masking | Phân biệt deny cột với mask giá trị; grant cột không thu hồi quyền rộng từ role khác. DDM không chống suy luận hoặc thay quyền. Source SQL cần chạy đúng Fabric surface, không lấy PostgreSQL syntax thay thế. |
| 3 | RLS trong semantic model | Cần fixture user→region nhiều-nhiều, unknown user, hai role cộng dồn và relationship active/hướng security filter. USERPRINCIPALNAME là identity, không phải mã Region. Không dùng LOOKUPVALUE trả một scalar khi người có nhiều vùng. |
| 4 | OLS ẩn bảng và cột | Giữ khác perspective; kiểm cả query trực tiếp đến cột, measure phụ thuộc cột và export. Không chỉ nhìn field list để nhận đã bảo mật; không đổi claim UI hiện hành nếu chưa kiểm Desktop/TMDL thật. |
| 5 | Người dùng thấy đúng dữ liệu của mình | Giữ test Viewer và phân biệt write access. Test as role có giới hạn, đặc biệt DirectQuery + SSO; thêm real Viewer negative test và kiểm nhiều role. Một lần View as không chứng minh mọi report/đường vào. |
| 6 | Đường file không đi qua các lớp trên | Đúng về bypass SQL/model rules. Cần cập nhật OneLake security không chỉ folder: có table RLS/CLS, engine/role combination được hỗ trợ. Broad ReadAll hoặc write role phải được xét, không mong role hẹp phủ định mọi quyền khác. |
| 7 | Direct Lake on OneLake và nguyên tắc chọn lớp | Fixed identity phù hợp khi consumers chỉ đọc qua model và không được đọc raw data; không phải mọi kiến trúc đều bắt buộc bỏ SSO. Nếu cần bảo vệ nhiều engine, thiết kế OneLake security và kiểm effective identity. Tái dùng caveat tài liệu chưa thống nhất của lô storage, không viết lại hướng dẫn fallback mâu thuẫn. |

Check OLS và Admin bypass giữ ý đúng, thêm phạm vi read-only consumer. Check thứ ba chọn semantic model tốt nhất trong options hiện có nhưng câu chắc chắn áp dụng quá tuyệt đối: RLS không áp cho model writer và không bảo vệ đường nguồn khác. Cần thêm giả thiết Viewer/read-only cùng identity đã kiểm trong lần sửa được duyệt; không tự đổi check lúc này.

## Từng bước learn: deployment-pipelines-git

| # | Bước | Nhận xét và bổ sung cần làm |
|---|---|---|
| 1 | Hai bài toán khác nhau | Giữ versioning khác environment promotion. Nêu rollback code khác rollback data/schema/credentials; đừng gọi Git là backup đầy đủ workspace. |
| 2 | Commit workspace lên Git | Giữ Admin kết nối; tách quyền kết nối với quyền commit/update trên từng item và repo/branch. Rows không sync không có nghĩa notebook text/query/parameter không thể chứa secret hoặc PII. Thêm diff review và không commit credentials. |
| 3 | Branch out cho từng developer | Giữ isolation; workspace riêng không tạo isolation khi connection vẫn trỏ Prod. Liệt kê capacity/quyền/tài nguyên và môi trường nguồn cho feature branch; không hứa mọi item tự clone đủ data. |
| 4 | Pull request rồi update | PR review thực hiện ở provider; update workspace là bước riêng, có thể conflict. Git private lab đã tái hiện hai branch sửa cùng measure text → conflict, abort giữ main, revert tạo commit khôi phục. Chưa chạy Fabric Git integration. |
| 5 | Deployment pipeline đưa qua stage | Làm rõ update item đã paired giữ ID/URL/quyền của **target**, không đồng nhất ID Dev = Test = Prod. First deploy tạo target identity riêng. Quy tắc số/tên stage cố định phù hợp trang process hiện hành; cần gắn phiên bản/UI, không phỏng đoán trang create UI cho phép sửa sau tạo. |
| 6 | Dữ liệu và cấu hình không được copy | Metadata không copy rows đúng. Nhưng existing target có thể giữ data/partitions khi thay đổi tương thích; không phải mọi deploy đều bắt buộc full refresh hay mất dữ liệu. Role definitions khác role membership. Credentials/schedule/permission phải xác minh ở target trước mở quyền. |
| 7 | Deployment rules đổi nguồn theo môi trường | Giữ supported rule matrix. OneLake dùng text M parameters + parameter rules; SQL endpoint dùng supported data-source rules. Kiểm actual bound workspace/item ID, identity, schema và refresh; deploy thành công không chứng minh không còn trỏ Dev. |
| 8 | Git cho phát triển, pipeline cho phát hành | Thêm gate metadata diff, source mapping, role membership, viewer test, refresh/freshness và rollback plan. Chỉ gọi API khi có quyền và môi trường được chỉ định; chưa có Fabric deployment thật trong lô này. |

Ba check: Git Admin/rule purpose giữ đáp án. Check refresh cần nói first deployment/new Import hoặc trường hợp yêu cầu nạp dữ liệu; existing compatible target có thể giữ partitions. Không thay nội dung check trước gate phê duyệt.

## Năm library: phát hiện cụ thể

### rls-ols-cls

SQL predicate đang so `@Region` với `USER_NAME()` nhưng ví dụ không định nghĩa Region chứa UPN; nếu Region là EU/APAC, analyst bình thường không match. Cần dùng cột identity đúng ý nghĩa hoặc bảng map user-region, có expected rows cho từng user. Manager bypass phải là quyền có chủ đích, không là chuỗi magic chép sang Prod. Prepared SQL cần chạy bằng principal không có quyền sửa policy.

Grant SELECT một tập cột không phủ định grant toàn bảng đã có qua nhóm/ReadData/write permission. Cần kiểm tổng quyền, không kết luận Salary bị bảo vệ chỉ từ một GRANT. SQL RLS là filter predicate; không gộp nhầm thành block predicate được hỗ trợ ở mọi surface. DDM là lớp trình bày và có thể bị suy luận. [Warehouse RLS](https://learn.microsoft.com/en-us/fabric/data-warehouse/row-level-security), [CLS](https://learn.microsoft.com/en-us/fabric/data-warehouse/column-level-security), [DDM](https://learn.microsoft.com/en-us/fabric/data-warehouse/dynamic-data-masking).

Dynamic RLS cần unknown user trả rỗng, một user nhiều vùng, group chồng và relationship test. RLS nhiều role cộng quyền theo tài liệu; không lấy role deny làm phép giao. View as có giới hạn, cần real Viewer test cho DirectQuery/SSO. USERPRINCIPALNAME là lựa chọn identity theo service, không luôn bền bất biến khi đổi tenant/guest mapping. [Power BI RLS](https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security).

Bảng Direct Lake lặp lỗi gom CLS/OLS denied-object với fallback; tham chiếu lô storage. OneLake security có table/column/row và grant model; có tổ hợp role không hỗ trợ, không thể áp một role hẹp để phủ định ReadAll đã cấp rộng. Tách OneLake security hiện hành với tên data access roles/preview cũ. [OneLake roles](https://learn.microsoft.com/en-us/fabric/onelake/security/get-started-onelake-security), [row/column](https://learn.microsoft.com/en-us/fabric/onelake/security/row-level-security).

### workspace-roles-item-permissions

Bảng role phù hợp nhập môn nhưng phải nói role tự cấp quyền gì, không nói Viewer tuyệt đối không thể đọc file nếu đã được cấp riêng OneLake role/item permission. Build cho tạo nội dung mới không tự tắt RLS. Service principal có role workspace không có nghĩa mọi API/item hỗ trợ hoặc RLS membership dùng được. ReadData rộng khác chỉ Read + T-SQL GRANT từng object/cột.

Thêm bài kiểm tổng quyền từ nhóm, item, workspace, source, protection policy và đường shortcut; kiểm quyền hiệu lực thay vì chỉ grant vừa thêm. Workspace identity cần workload hỗ trợ, network resource rule và quyền dữ liệu đích. Trusted workspace access hiện yêu cầu purchased F capacity, không trial; không đồng nghĩa private endpoint. [Workspace roles](https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces), [trusted access](https://learn.microsoft.com/en-us/fabric/security/security-trusted-workspace-access).

### sensitivity-labels-endorsement

Phải sửa câu label không cấp/ngăn quyền trong Fabric thành phân biệt **classification/file protection** với **Fabric protection access-control policy gắn label**. Policy thứ hai có thể chặn truy cập item thuộc phạm vi hỗ trợ; bản thân badge không tự cấp thêm quyền. Các trang protected label và protection policy có mục tiêu khác nhau, không chọn một câu rồi phủ nhận câu còn lại. [Protected labels](https://learn.microsoft.com/en-us/fabric/governance/protected-sensitivity-labels), [protection policies](https://learn.microsoft.com/en-us/fabric/governance/protection-policies-overview).

Export inheritance chỉ cho supported Power BI export paths/formats, không mọi file/CSV. Downstream creation/update, default label, mandatory label và downgrade justification là các cơ chế khác. Domain default không phải hard minimum và có logic không đè label thủ công; mandatory không phải được gỡ chỉ cần ghi lý do. Nêu tenant policy/permission và test file export bằng tài khoản recipient khi có môi trường. [Information protection](https://learn.microsoft.com/en-us/fabric/governance/information-protection), [domain default](https://learn.microsoft.com/en-us/fabric/governance/domain-default-sensitivity-label), [mandatory](https://learn.microsoft.com/en-us/fabric/governance/mandatory-label-policy).

Giữ endorsement không mã hóa/không cấp quyền; badge certified không tự chứng minh số liệu đúng. Lineage/impact hữu ích nhưng phụ thuộc quyền, item hỗ trợ và khả năng phát hiện dependency; dynamic SQL/external client có thể ngoài sơ đồ. Không hứa danh sách hạ lưu đầy đủ chỉ từ một màn hình.

### git-deployment-pipelines

Giữ PBIP/TMDL cho diff/merge, không coi merge thành công là DAX/schema hợp lệ hoặc deploy được. Git lưu text có thể chứa secret dù không chứa row store. Các item được hỗ trợ/không hỗ trợ và serialization có thể đổi, cần kiểm manifest chính thức trước sync/delete.

Paired target giữ identity riêng qua các lần update. Không copy dữ liệu từ nguồn nhưng existing target có thể giữ data/partitions; refresh bắt buộc cho first deploy hoặc thay đổi yêu cầu reprocessing. Lưu ba target IDs, parameters và data freshness trong acceptance. Nguyên tắc này không cần mô phỏng thêm API Fabric giả. [Deployment process](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/understand-the-deployment-process), [rules](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/create-rules), [Direct Lake development](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-develop).

Tài liệu Git/pipeline công bố thay đổi quyền item liên quan labels bắt đầu **28/02/2027**, là tương lai so với ngày review 04/12/2026. Không mô tả điều kiện tương lai là đang enforced; cần ghi timeline khi duyệt nội dung. [Git process](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/git-integration-process), [assign pipeline](https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/assign-pipeline).

### xmla-external-tools

Read-write endpoint là điều kiện cần để ghi, không cấp writer permission cho mọi người trong capacity. Build cho đọc vẫn bị RLS/OLS khi không có write. DAX Studio query khác quyền trace/DMV/Server Timings: không hứa ai chỉ có Build cũng xem mọi trace. Service principal automation cần API/tenant/ownership được hỗ trợ, không thêm vào RLS role như user để giả lập consumer.

Không chịu scheduled-refresh timeout không có nghĩa miễn mọi timeout client/query/resource/throttling. ALM Toolkit selective metadata có thể giữ partition khi cấu hình đúng; Tabular Editor deploy toàn model hoặc schema phá vỡ vẫn có thể đụng partitions. Chưa chạy XMLA/TOM/DAX Studio/Power BI Desktop nên không nhận nghiệm thu snippet Semantic Link Labs hay những claim chỉ công cụ ngoài mới làm được. [XMLA](https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-connect-tools).

## Thực hành đã chạy

Tái dùng đúng lab PostgreSQL của data-eng, không chép article. PostgreSQL 16.15 chạy cluster tạm, Unix socket riêng, TCP tắt: maria thấy 2 dòng/paid 16000 cents, tuan 2/3000, nomap 0/0; 12 phép đọc cột/SELECT */SET ROLE/sửa mapping bị từ chối. Owner trước FORCE thấy 4, sau FORCE 0, BYPASSRLS và superuser vẫn 4. Đây là hành vi PostgreSQL thực, **không chứng minh** Fabric T-SQL, model RLS, OneLake, Entra hay token authentication. Cluster stop và fixture được dọn bởi finally của helper nguồn.

Native Git ở repo tạm không remote: hai branch sửa cùng dòng text, merge exit 1/conflict, merge abort giữ nhánh main, revert tạo commit phục hồi. File `.dax` chỉ là text, không được parser DAX chạy; chưa gọi Fabric Git API/PR provider hoặc deployment service. Không commit/push repo learning-os trong lab.

[Runner](practice/check_security_lifecycle_reference.py), receipts `security-postgres-reference.json`, `security-postgres-reuse.json`, `lifecycle-git-reference.json` trong runtime-evidence. Lần đầu trỏ thiếu `/files` của private runtime nên initdb chưa chạy; receipt lỗi giữ riêng, lần sau dùng đường dẫn đã kiểm và đạt. Không che lỗi lần chạy đầu.

## Nhận xét từng câu Maintain

| Bank | Câu | Kết luận |
|---|---|---|
| maintain-1 | 1 | Read+ReadData đúng trong lựa chọn; thêm điều kiện không có grant/role rộng khác. |
| maintain-1 | 2 | RLS SQL đúng; label/policy không thay row predicate; map Region/identity phải hợp nghĩa. |
| maintain-1 | 3 | Writer bypass RLS phù hợp; giữ. |
| maintain-1 | 4 | OLS đúng với consumer read-only; kiểm query/measure chứ không chỉ field list. |
| maintain-1 | 5 | Tabular Editor phù hợp lựa chọn; claim không có UI gốc cần kiểm phiên bản trước sửa. |
| maintain-1 | 6 | Certifier được cho phép đúng; thêm quyền item cần thiết trong bài giảng, chưa đổi câu. |
| maintain-1 | 7 | Hai lựa chọn endorsement hợp lý theo scope; không nhận badge là kiểm toán chất lượng. |
| maintain-1 | 8 | Inheritance creation cần label feature/path/policy được hỗ trợ; đề explanation có điều kiện. |
| maintain-1 | 9 | Impact analysis đúng công cụ; không hứa mọi dependency được phát hiện. |
| maintain-1 | 10 | Workspace Admin connect Git phù hợp; giữ. |
| maintain-1 | 11 | Feature workspace/PR phù hợp; nguồn data cần isolation riêng. |
| maintain-1 | 12 | PBIP/TMDL phù hợp mục tiêu diff text; giữ. |
| maintain-1 | 13 | Rules đúng khi supported item/connector; thêm validate binding target. |
| maintain-1 | 14 | XMLA selective metadata đúng hướng; không tự bảo đảm giữ partitions từ tên tool. |
| maintain-1 | 15 | Read-only endpoint là nguyên nhân hợp lý; cần thêm writer permission cho nghiệm thu thực. |
| maintain-1 | 16 | BPA phù hợp tự động rà rules, không proof measure đúng; giữ. |
| maintain-1 | 17 | Tenant-wide scope quá rộng cho Monitoring hub; đề làm rõ item có quyền/phạm vi hỗ trợ. |
| maintain-1 | 18 | Capacity Metrics phù hợp mục tiêu CU theo item; giữ, chưa có capacity lab. |
| maintain-1 | 19 | Stem không nói on OneLake, đáp án lại dựa riêng mode đó; đề bổ sung mode/consumer/raw-access. |
| maintain-1 | 20 | Viewer đúng tên role được hỏi; không phủ nhận item permission cấp riêng. |
| maintain-1 | 21 | ReadAll đúng tên broad permission, không là cách duy nhất có quyền đọc file. |
| maintain-2 | 1 | F64/P là điều kiện capacity cho free viewer, vẫn cần quyền và điều kiện license/access khác. |
| maintain-2 | 2 | Quyền Git/repo có thể là nguyên nhân; không nói label không bao giờ ảnh hưởng workflow. |
| maintain-2 | 3 | Gần trùng maintain-1 Q9; đề thay bằng tình huống broad ReadAll không bị role hẹp phủ định. |
| maintain-2 | 4 | Số stage 2–10/rules phù hợp docs hiện hành; giữ. |
| maintain-2 | 5 | OneLake limited-folder role đúng cơ chế; cần không có quyền rộng khác. |
| maintain-2 | 6 | Label encryption phù hợp supported Excel export; thêm điều kiện format/path/recipient rights. |
| maintain-2 | 7 | TWA cần purchased F, workspace identity, data-plane rights và resource instance rule; không trial. |
| maintain-2 | 8 | Stem thiếu Import/first deploy, trong khi explanation dựa Import; đề làm rõ. |
| maintain-2 | 9 | Labs đúng mục tiêu BPA/TOM, chưa chạy thư viện thật; giữ. |
| maintain-2 | 10 | OneLake text M parameter/rules đúng tài liệu, phải verify actual binding. |
| maintain-2 | 11 | Build đúng mục tiêu tạo report/Excel; không tự cấp data-source/read-row vượt RLS. |
| maintain-2 | 12 | Monitoring phù hợp nhưng nightly log query cần setup/retention/coverage, không chỉ chọn UI. |
| maintain-2 | 13 | Purview audit phù hợp điều tra activity, không hứa bắt mọi cell/file read. |
| maintain-2 | 14 | Role grants cộng dồn đúng; kiểm quyền từ nguồn khác, không dùng Viewer để hạ Contributor. |
| maintain-2 | 15 | Managed connection/Key Vault đúng hướng; notebook SDK không chạy nguyên xi trong Dataflow. |
| maintain-2 | 16 | Domain default, minimum, mandatory và justification bị gộp; đề làm rõ policy được hỏi. |
| maintain-2 | 17 | Azure SQL mirror tạo mirrored database item, không phải lakehouse; đề sửa stem và giải thích cost theo workload. |
| maintain-2 | 18 | Certified đúng text answer; giữ, phân biệt endorsement với bảo đảm dữ liệu. |

[51 nhận xét thẻ](security-lifecycle-card-review.md), [24 đề sửa cụ thể](security-lifecycle-question-proposals.md). Sáu stem cần duyệt; còn semantic-duplicate audit toàn bank/deck và các nguồn ngoài phạm vi, không đánh dấu duplicate-free.
