# Unity Catalog/governance — review chi tiết, chưa sửa nguồn

Phạm vi thêm: một learn (7 step, 3 check), một library, 28 thẻ và cả 24 câu
`questions/governance.yaml`. Đây là đọc/review kiến thức chung; chưa chốt
Associate/Professional, blueprint, hoặc nghiệm thu runtime UC.

## Từng bước learn

| Bước | Kết luận và hướng sửa |
|---|---|
| 1. Quyền rải rác | Giữ vấn đề quản trị tập trung. Ví dụ cần một bảng và hai workspace thay vì ngầm cho rằng mọi bảng legacy đều là bản sao vật lý. |
| 2. Metastore là gốc | Gắn scope account/region và điều kiện assign. Cùng metastore không bảo đảm cùng access: workspace binding, identity, compute và object grants còn quyết định. Không đồng nhất metastore-level privileges với quyền kế thừa mọi object con. |
| 3. Namespace | Giữ ba cấp. Phân biệt USE để chọn context với GRANT USE để cho phép truy cập. Chỉ viết sales.orders sau khi đã chọn catalog phù hợp. |
| 4. GRANT | Bộ USE CATALOG + USE SCHEMA + SELECT cho table read đúng. Thêm nhóm account/prerequisites và kiểm bằng identity không phải owner/admin, có cả ca bị từ chối. |
| 5. Kế thừa | SELECT schema áp dụng cho table/view phù hợp hiện có và tương lai, không mọi loại quyền/object. REVOKE ở bảng không tự hủy schema grant/group grant khác; cần xem effective access. Không dựng DENY giả từ một lệnh revoke. |
| 6. Lineage | Giữ impact analysis nhưng không hứa graph đầy đủ: quyền xem, UC registration, DataFrame/SQL interfaces và coverage có giới hạn. Dữ liệu nhánh chưa từng chạy hoặc UDF opaque không tự có complete column lineage. |
| 7. Lọc/che | Thêm identity/group mapping, null/unknown region policy và kiểm hai users. Mask không encryption hoặc ngăn reader lưu kết quả; table policy, ABAC và dynamic view chọn theo phạm vi. |

Ba check giữ đáp án. Check kế thừa cần giới hạn explanation theo SELECT trên
tables/views, tránh suy EXECUTE/volume grants hoặc metastore inheritance.

## Library: các sửa cần thiết

GRANT mẫu đã có đủ usage, giữ. Thêm ca REVOKE table nhưng user còn SELECT
qua schema/group khác, và tách SHOW GRANTS khỏi việc tự chứng minh mọi effective
path. ALL PRIVILEGES không bao gồm mọi special privilege, MANAGE không tự
cho đọc dữ liệu. [Permissions concepts](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/permissions-concepts),
[privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference).

Volume ví dụ đọc cần USE CATALOG/USE SCHEMA/READ VOLUME và quyền tạo volume
trước đó. Ghi, cập nhật hoặc xóa file cần READ VOLUME cùng WRITE VOLUME;
không đồng nhất location-level READ FILES với quyền trên bảng/volume.
[Volume permissions](https://docs.databricks.com/aws/en/volumes/privileges).

Đoạn mask có main.gov và main.sales.customers chưa tạo, chưa có schema/input
fixture/quyền gắn function; phải bổ sung để bài tự chạy được. Governed tags
và ABAC khác tag phân loại đơn thuần. Dynamic view còn có use case riêng,
không mô tả chỉ là cách cũ nên thay mọi nơi. Return type mask có thể khớp hoặc
cast được, không mọi trường hợp bắt buộc giống hệt.
[Filters/masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks).

Lineage không là bằng chứng mọi read event đã được audit; system là catalog,
có schema access/billing/compute, mỗi bảng có coverage/retention/region/quyền.
Không hứa liệt kê đủ mọi người chỉ từ một SELECT không lọc action/service/context.
[Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage),
[audit table](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs).

Managed DROP khác external DROP và không xóa ngay theo một thời hạn cố định cho
mọi cấu hình. UNDROP có recovery window và quyền/parent dependencies; không là
backup độc lập hoặc time travel tự recreate bảng. Tài liệu hiện có recovery
period cấu hình ở catalog/schema, nên ghi mặc định thay vì tuyệt đối bảy ngày.
[UNDROP](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-undrop-table).

Sharing không cần một exported replica riêng nhưng người nhận phải đọc bytes
và có thể lưu kết quả. Read-only bảo vệ nguồn khỏi writer recipient; không phải
cam kết chống sao chép. Federation cũng có query data transfer, chi phí và source
permissions. Không dùng khẩu hiệu zero-copy thay ranh giới bảo mật.
[Share access](https://docs.databricks.com/aws/en/opensharing/create-share).

## Bài thực hành cần có khi sửa sau duyệt

Dùng main.sales.customers với bốn rows giả: EU/APAC/unknown và email giả;
hai account groups regional-analysts/pii-readers, một automation principal.
Lập expected rows/masked cells cho từng identity, kiểm negative SELECT/volume
write và inherited-grant path, rồi lưu event IDs và ảnh lineage. Chạy bằng
principal tối thiểu thay vì owner/admin. Đây là đề fixture, chưa chạy UC.

Tái dùng data-eng PII, quyền tối thiểu, row-level security và SCD; dẫn bài nền
thay vì chép lại lý thuyết. PostgreSQL RLS hoặc local CASE không chứng minh
Unity Catalog đã áp đúng policy.

## Native Delta constraints đã chạy

[Runner](practice/check_delta_constraints.py) dùng delta-rs 1.7.0/pyarrow 26.0.1:

- CHECK quantity >= 0: append batch [2,-1] bị từ chối, version/committed rows
  giữ nguyên; 0 và số dương được chấp nhận.
- NULL bị từ chối bởi CHECK trên engine này. Khi policy thực sự cho NULL,
  CHECK quantity IS NULL OR quantity >= 0 chấp nhận NULL và vẫn từ chối -1.
- NOT NULL trong schema từ chối append NULL.
- Thêm CHECK vào bảng đang có -1 thất bại; không tạo constraint/commit mới.

Không đồng nhất CHECK với filter loại dòng hoặc expectation warn. Bằng chứng
là native Delta API, không chạy ALTER TABLE SQL nguyên văn trên Databricks,
không kiểm GRANT, mask, lineage, UNDROP hoặc sharing. Fixture tạm đã dọn,
không thay nguồn/ID/D1. [Biên nhận](practice/runtime-evidence/delta-constraints.json).

## Từng câu trong bank governance

| Câu | Kết luận |
|---|---|
| 1 | Namespace đúng; giữ. |
| 2 | Bộ quyền đọc đúng; giới hạn mục tiêu table read, không tự xóa các grant đã có. |
| 3 | Cú pháp group có backticks đúng; cần usage prerequisites để đọc thực sự. |
| 4 | Kế thừa SELECT đúng nhưng option “all objects” quá rộng; đề sửa option/explanation, giữ ID. |
| 5 | Column mask đúng; thêm function/quyền/runtime, không encryption. |
| 6 | Lineage đúng hướng; không đảm bảo mọi downstream được capture hoặc user nhìn đủ graph. |
| 7 | External DROP giữ data đúng; managed lifecycle không xóa ngay tức thì. |
| 8 | External location đúng; location privilege không tự SELECT bảng. |
| 9 | Volume đúng; usage/file permissions vẫn cần. |
| 10 | Chọn open sharing đúng mục tiêu nhưng “without copying to partner systems” quá tuyệt đối; đề làm rõ không duy trì exported replica riêng. |
| 11 | Audit table phù hợp, nhưng cần enablement/quyền/region/action/context để điều tra; không đảm bảo mọi read ngoài UC có log. |
| 12 | Native CHECK reject negative đã kiểm; không loại riêng bad row, reject transaction. NULL policy phải explicit. |
| 13 | UC securables đúng; notebook cell không thuộc namespace này. |
| 14 | Trùng quyết định inheritance với Q4; cần thay một câu sau duyệt. |
| 15 | Group giảm quản trị grants đúng; membership khác job execution identity, propagation không giả định tức thì. |
| 16 | Group/SP owner đúng; không cấp broad ALL để thay quyền run-as. |
| 17 | CREATE EXTERNAL TABLE + CREATE TABLE đúng phần chính nhưng thiếu usage prerequisites trong explanation. |
| 18 | Storage credential đúng, difficulty 3 chỉ là recall, lệch cần xem lại khi blueprint được duyệt. |
| 19 | Row filter đúng; thêm unknown region fail-closed policy và mapping. |
| 20 | Trùng quyết định column-lineage với Q6; cần tình huống khác. |
| 21 | Trùng quyết định enforced CHECK với Q12 dù câu ngắn hơn; cần thay một câu. |
| 22 | Mask/least-grant/filter đúng; VACUUM không access control hay instant secure erasure. |
| 23 | Trùng quyết định audit table với Q11; cần tình huống khác. |
| 24 | UNDROP đúng trong window/support/permissions; thời hạn mặc định có thể cấu hình, không backup vô hạn. |

Đề canonical: giữ Q4, Q6, Q12, Q11; cần đề thay Q14, Q20, Q21, Q23 và old→new
được duyệt trước áp dụng. Thêm bốn cặp này vào bốn cặp ingestion đang chờ;
chưa audit hết toàn track, chưa nhận duplicate-free. Source ID hiện vẫn giữ nguyên.
