# 12 đề sửa governance — chưa áp dụng

11 đề giữ ID; Q10 cần đổi stem/ID. Ngoài explanation, Q4 sửa option quá rộng;
mọi answer/type/difficulty giữ nguyên. Các cặp trùng còn cần đề thay riêng.

## governance Q2

- Explanation đề xuất: “Để đọc bảng nêu trong đề, bộ quyền phù hợp là USE CATALOG trên main, USE SCHEMA trên main.sales và SELECT trên orders. Chỉ SELECT không đủ usage, còn MODIFY không cấp quyền đọc. Đây là bộ grant tối thiểu cho đường table read, không chứng minh nhóm đã mất mọi quyền khác; phải kiểm existing/inherited grants, memberships và bindings.”

## governance Q3

- Explanation đề xuất: “GRANT SELECT ON TABLE ... TO principal là cú pháp phù hợp; tên group có dấu gạch nối đặt trong backticks, không thêm TO USER. Lệnh này cấp SELECT nhưng để đọc thực tế vẫn cần USE CATALOG/USE SCHEMA, workspace/compute hỗ trợ và không bị giới hạn bởi policy khác. SELECT không phải READ, và quyền data khác quyền quản lý grants.”

## governance Q4

- Option 1 đề xuất: “Yes — SELECT on the schema applies to its current and future tables, provided the group has the required usage privileges”
- Explanation đề xuất: “SELECT được cấp trên schema áp dụng cho tables/views phù hợp hiện có và tương lai bên trong, với usage prerequisites như đề đã cho. Không suy SELECT cấp EXECUTE cho function hoặc READ VOLUME; quyền khác còn theo loại object. REVOKE ở bảng không tự chặn SELECT vẫn được thừa hưởng từ schema/group khác. Kế thừa này không đồng nghĩa mọi metastore privilege đều cascade.”

## governance Q6

- Explanation đề xuất: “Lineage hỗ trợ impact analysis ở mức bảng/cột trong các workload UC được hỗ trợ. Graph phụ thuộc execution coverage, UC registration, quyền xem và giới hạn interface/UDF/path; không bảo đảm mọi downstream tool hoặc cột đều hiện đầy đủ. DESCRIBE DETAIL không thay dependency graph. Trước rename cần kiểm cả các phụ thuộc ngoài coverage và đánh giá thay đổi bằng workload thực.”

## governance Q7

- Explanation đề xuất: “DROP external table gỡ đăng ký metadata nhưng không xóa underlying files của external location, nên phải quản lý storage lifecycle riêng. Managed table có data lifecycle và recovery policy do UC quản lý, không đồng nghĩa xóa vật lý ngay lập tức. Metadata DROP không làm mất mọi đường truy cập cloud IAM khác; table access và direct storage access phải được kiểm riêng.”

## governance Q10

- Stem đề xuất: “A company must share a live, read-only Delta table with a partner that does NOT use Databricks, without maintaining a separate exported replica for that partner. What should they use?”
- Explanation đề xuất: “Open sharing cho phép recipient ngoài Databricks đọc qua credential và supported clients mà provider không cần vận hành một exported replica riêng. Reader vẫn nhận bytes và có thể lưu kết quả; read-only ngăn sửa nguồn qua quyền được chia sẻ, không ngăn mọi sao chép. Cần cấu hình recipient authentication, share privileges, storage/network và lifecycle phù hợp; Databricks-to-Databricks có recipient UC requirements khác.”

## governance Q11

- Explanation đề xuất: “system.access.audit là nguồn queryable phù hợp để điều tra access events được ghi nhận. Cần quyền, bảng được cung cấp trong region/metastore tương ứng, retention phù hợp và lọc service/action, identity, target, thời gian và outcome. Có thể cần đối chiếu query history/cloud logs theo đường truy cập; không cam kết log này chứa mọi read ngoài UC. DESCRIBE HISTORY không thay read audit trail.”

## governance Q12

- Explanation đề xuất: “CHECK quantity >= 0 được kiểm trước commit; vi phạm làm transaction thất bại, không chỉ bỏ riêng bad row. Native delta-rs fixture đã từ chối batch có -1 và giữ nguyên committed version/rows. Nếu NULL là dữ liệu hợp lệ phải viết policy explicit, chẳng hạn quantity IS NULL OR quantity >= 0; không mượn NULL semantics của SQL engine khác hoặc expectation warn. Chưa chạy Databricks SQL cho câu này.”

## governance Q17

- Explanation đề xuất: “Với external location đã bao phủ path, cần CREATE EXTERNAL TABLE trên location cùng CREATE TABLE trên schema đích, và USE CATALOG/USE SCHEMA ở các cấp cha. Cần identity/storage support và cloud permissions do credential quản lý; READ FILES không tự thay mọi object-creation privilege. CREATE VOLUME/USE CONNECTION/MODIFY như các options khác không tạo bộ quyền cần cho thao tác này.”

## governance Q19

- Explanation đề xuất: “Row filter áp predicate theo identity để giới hạn rows từ bảng mà không yêu cầu sửa mọi query. Phải thiết kế mapping user/group sang region, policy cho unknown/NULL và function/runtime/privileges được hỗ trợ, rồi kiểm bằng users tối thiểu. Column mask thay giá trị cột, không tự chọn region được phép. Policy query-time không bảo vệ các bản sao đã được xuất ngoài ranh giới quản trị.”

## governance Q22

- Explanation đề xuất: “Mask, grant tối thiểu và row filter giới hạn truy cập PII theo policy và identity trong đường UC được hỗ trợ; cần kiểm cả inherited/group grants và dữ liệu được export. VACUUM dọn các data files đủ điều kiện retention, không cấp/thu hồi access, không tự che PII và không chứng minh mọi backup/cache/copy đã bị xóa an toàn.”

## governance Q24

- Explanation đề xuất: “UNDROP TABLE là lựa chọn khôi phục UC relation trong recovery window được hỗ trợ, với quyền và parent catalog/schema còn tồn tại. Tài liệu hiện quy định mặc định 7 ngày và có thể cấu hình recovery period tại catalog/schema; không coi mọi bảng luôn có chính xác cùng thời hạn. Phải kiểm loại relation, dependencies và quyền trước chạy; time travel không tự recreate tên bảng đã drop và UNDROP không thay backup độc lập.”
