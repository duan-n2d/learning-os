---
title: "B4 lab: quyền truy cập, PII và bằng chứng xóa"
summary: "Nối dữ liệu B3 vào PostgreSQL RLS/CLS, thử cả quyền được phép/bị từ chối và chứng minh snapshot Iceberg cũ vẫn giữ dữ liệu sau DELETE."
category: "Thực hành dữ liệu"
order: 105
concepts: [security/access-control, data/pii-protection, data/data-quality]
tags: [governance, privacy, postgresql, iceberg, b4, lab]
---
# B4 lab: quyền truy cập, PII và bằng chứng xóa

## Từ chính sách tới phép thử

Một tag `confidential` không tự chặn SELECT. Bạn cần nói được chính sách bảo vệ
tài nguyên gì, danh tính nào, engine nào cưỡng chế và đường nào còn có thể vượt
qua. Lab dùng lại bốn order live sau thay đổi B3. Chỉ dùng định danh và email
tổng hợp `example.invalid`; không lấy dữ liệu khách thật để thử phân quyền.

Chuẩn bị: đọc grant/revoke, primary key, NULL và transaction; phân biệt role
ứng dụng với owner bảng. Đọc [bài truy cập](/library/data-eng/access-control-rbac-rls-cls)
trước khi chạy. Với PostgreSQL, `session_user` là danh tính ban đầu của kết nối;
`current_user` là role đang thực thi, có thể đổi bởi SET ROLE hợp lệ. Policy
dựa current_user chỉ đúng khi đường kết nối/role được kiểm soát. LLM không được
tự chọn tenant, sửa mapping hay giữ tài khoản có thể đổi sang owner.

## PostgreSQL thật: thử quyền bằng kết nối riêng

Runner `practice/b4_postgres.py` cần Linux/WSL và PostgreSQL 16 gồm initdb,
pg_ctl, postgres, psql cùng share files. Tham số runtime trỏ vào thư mục chứa
`usr/` của bộ package đã giải nén. Có thể tạo thư mục runtime bằng cách tải
package từ nguồn phân phối tin cậy và giải nén, không cần cấu hình system service.
Trên máy kiểm, PostgreSQL 16.15 Ubuntu chạy bằng tài khoản OS thường, metadata
và data nằm trong thư mục tạm của runner.

```sh
python content/tracks/data-eng/practice/b4_postgres.py --runtime /path/to/postgres/files --out /tmp/b4-postgres-results.json
```

Đây là cách chạy bộ package giải nén của lab, không phải lệnh cài PostgreSQL
chung cho mọi OS. Cluster chỉ mở Unix socket trong thư mục riêng mode 0700,
không mở TCP; local trust chỉ phục vụ fixture. Không sao cấu hình trust này
sang production. Runner stop cluster trong finally khi thành công hoặc lỗi.

Ba role Maria, Tuấn và nomap có LOGIN nhưng không có SUPERUSER/BYPASSRLS. Mapping
gán Maria tới sales market EU, Tuấn tới APAC. Bảng mapping cũng bật RLS chỉ cho
đọc dòng của chính current_user. Các analyst chỉ được SELECT cột order_id,
region, amount_cents, status; email bị loại khỏi grant.

| Kết nối | Dòng thấy | Paid cents | Đọc email/SELECT * | SET ROLE owner/sửa mapping |
|---|---:|---:|---|---|
| maria | 2 | 16000 | Bị từ chối | Bị từ chối |
| tuan | 2 | 3000 | Bị từ chối | Bị từ chối |
| nomap | 0 | 0 | Bị từ chối | Bị từ chối |

Runner dùng COUNT(order_id) để chỉ rõ cột đã cấp quyền. COUNT(*) đếm dòng và SELECT * đọc mọi cột là hai thao tác khác nhau; không suy quyền của chúng giống nhau.
SUM chỉ cộng status paid, đơn refunded vẫn có thể nằm trong phạm vi được đọc
nhưng không được cộng vào paid revenue. Runner kiểm 12 trường hợp từ chối,
không chỉ kiểm vài truy vấn SELECT thành công. Mỗi lần dùng `psql -U` riêng;
một phiên admin SET ROLE xuống analyst không đại diện đầy đủ khả năng nâng
quyền của một kết nối analyst thật.

Role lab_owner sở hữu bảng nhưng không có mapping: trước FORCE thấy 4 dòng;
sau FORCE thấy 0. Superuser và role có BYPASSRLS vẫn thấy 4 sau FORCE. Owner
còn có quyền sửa policy, nên FORCE không làm owner thành tài khoản ứng dụng
an toàn. Bài tập thêm: bỏ policy trong cluster fixture, giữ RLS bật và dự đoán
default deny của analyst; ghi rõ bạn thay gì trước khi đối chiếu kết quả.

Lab kiểm authorization PostgreSQL, chưa kiểm IdP, thu hồi token, Trino, cloud
IAM hoặc ai có thể đọc file Parquet trực tiếp. Chặn query trong một engine
không đủ nếu credential storage vẫn cho người dùng đọc toàn bộ dữ liệu.

## Quyền riêng tư: không xuất khi trạng thái chưa rõ

Runner `practice/b4_privacy.py` thực thi SQL view trong bài PII, không chép
thêm một bản query dễ lệch. Fixture có năm khách: một người được duyệt export,
một người opt-out, một người preference NULL, một người chưa có mapping và một
người chưa được duyệt mục đích. Theo **chính sách lab**, chỉ người đầu được xuất;
sau khi bật opt-out cho họ, view trả 0 dòng.

```sh
# Dùng venv có PyArrow, PyIceberg SQL extras và fsspec như lab B2.
python content/tracks/data-eng/practice/b4_privacy.py --out /tmp/b4-privacy-results.json
```

Email hash của fixture chỉ là chuỗi tổng hợp, không phải cơ chế ẩn danh. Hash
hoặc token có thể vẫn liên kết một người giữa nhiều dataset; không tự suy ra
được quyền gửi nó tới đối tác quảng cáo. Cờ export_approved ghi quyết định đã
review, không phải cách SQL tự tạo consent hay chứng nhận tuân thủ pháp luật.

## Iceberg: xóa khỏi current khác xóa khỏi lịch sử

Runner tạo bảng Iceberg thực bằng PyIceberg/SQLite catalog/local files, nạp
bốn order B3 và lưu snapshot ID. DELETE C001 làm current còn hai dòng. Nhưng
đọc snapshot trước DELETE vẫn trả đủ bốn dòng; runner mở lại các file cũ và
kiểm Parquet header để chứng minh dữ liệu vật lý còn đọc được trong fixture.
Kết quả JSON cố ý ghi `physical_erasure_verified: false`.

Đây là bằng chứng giới hạn của logical delete, không phải lỗi test cần chữa
bằng cách bỏ assertion hoặc xóa cưỡng bức file. Nếu nghiệp vụ yêu cầu purge,
lập danh sách snapshot/branch/tag, raw, mart, index, cache, replicas, object
versions và backup; phối hợp retention/legal hold đã duyệt rồi kiểm từng nơi.
Orphan cleanup không được xóa file của writer đang hoạt động. Bản khôi phục
từ backup cần áp lại yêu cầu xóa trước khi phục vụ dữ liệu. Không ghi yêu cầu
đã hoàn tất toàn bộ khi backup vẫn đang chờ hết hạn mà chưa có kiểm soát rõ.

## Đối soát cũng cần phản ví dụ

Cùng runner thử SQL SUM trên bảng rỗng và giá trị NULL: difference đều là
NULL, không phải TRUE cho điều kiện difference <> 0. Sau đó nguồn 100/200 so
với đích 150/150 cho cùng tổng 300 nhưng hai dòng đều sai. Hãy kiểm NOT NULL,
keys, grain, partition scope và từng giá trị trước khi dùng tổng như bằng chứng.
Không lấp mọi NULL bằng 0 rồi vô tình che mất dữ liệu chưa nạp.

Nộp JSON PostgreSQL, JSON privacy và ma trận control/evidence: policy, nơi
cưỡng chế, test được phép, test từ chối, owner và phần chưa kiểm. Nếu chỉ có
SQL chạy trên SQLite, chưa được ghi đã kiểm RLS PostgreSQL. Nếu current SELECT
không còn chủ thể, chưa được ghi đã xóa vật lý mọi bản sao. Đọc thêm
[PII](/library/data-eng/privacy-and-pii-protection) và
[Threat modeling](/library/data-eng/security-posture-and-threat-modeling).

Nguồn: [PostgreSQL RLS](https://www.postgresql.org/docs/16/ddl-rowsecurity.html),
[Iceberg maintenance](https://iceberg.apache.org/docs/latest/maintenance/).
