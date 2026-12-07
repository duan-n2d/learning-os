---
title: "Professional B4: Tính quyền hiệu lực và ABAC"
summary: "Lab đọc ma trận quyền Unity Catalog, phân biệt ownership/metadata/data access, chuẩn hóa governed tags và kiểm ABAC bằng test âm/dương."
category: Databricks Professional
level: Advanced
minutes: 35
order: 40
tags:
  - unity-catalog
  - governance
  - abac
---

# Mục tiêu

Kết thúc lab, bạn có thể giải thích *vì sao* một principal truy cập được hoặc bị từ chối, thay vì nhìn một dòng grant rồi đoán. Mỗi quyết định phải nêu object, principal, nguồn grant, quyền trên parent và policy/tag liên quan.

## 1. Bắt đầu bằng sơ đồ object và identity

Dùng catalog `sales`, schema `curated`, các bảng `orders`, `customers` và `employee_payroll`. Có ba group: `analytics-readers`, `regional-analysts`, `data-stewards`; job dùng service principal `sales-refresh`. Không gán quyền runtime cho tài khoản cá nhân của người tạo job.

| Principal | Công việc | Quyền cần có |
|---|---|---|
| `analytics-readers` | Đọc bảng curated | `USE CATALOG`, `USE SCHEMA`, `SELECT` ở phạm vi cần dùng |
| `regional-analysts` | Phân tích đơn hàng trong vùng được phép | Quyền đọc cùng row filter theo identity/region đã kiểm |
| `data-stewards` | Gán nhãn đã duyệt, không chạy pipeline | Quyền assign governed tag theo taxonomy và quyền quản lý policy cần thiết |
| `sales-refresh` | Nạp dữ liệu theo lịch | Chỉ quyền ghi/đọc vào đối tượng của job và credential được phê duyệt |

Đây là mục tiêu thiết kế, không phải cú pháp grant hoàn chỉnh. Kiểm privilege reference của loại object và phiên bản metastore trước khi chạy SQL trong workspace.

## 2. Tính quyền hiệu lực từng lớp

Unity Catalog có hierarchy catalog → schema → table/view/volume/function. Grant trên catalog hoặc schema có thể kế thừa xuống object con hiện có và tương lai. Để đọc bảng, principal còn cần `USE CATALOG` và `USE SCHEMA` ở parent thích hợp. Vì vậy hãy ghi ma trận riêng cho từng lớp:

| Check | `analytics-readers` ban đầu | Cần kiểm |
|---|---|---|
| Có membership group thật không? | Chưa biết | IdP/SCIM hoặc account console |
| Catalog được workspace này dùng không? | Chưa biết | Workspace-catalog binding |
| `USE CATALOG` và `USE SCHEMA`? | Chưa biết | Grants ở đúng parent |
| `SELECT` trên bảng? | Có thể được kế thừa | Grant ở table/schema/catalog, không suy đoán từ owner |
| Row/column policy? | Có thể có | ABAC và table-level filters/masks |

**Case A:** group có `SELECT` ở schema nhưng thiếu `USE CATALOG`. Kết quả là query không đủ điều kiện truy cập dù grant data tồn tại. Thêm usage đúng tầng rồi thử lại.

**Case B:** group có quyền đầy đủ nhưng catalog không bound cho workspace đang chạy query. Workspace binding vẫn giới hạn khả năng truy cập; một grant riêng không vượt qua ranh giới này.

**Case C:** người dùng có `MANAGE`. Điều này cho phép quản lý grants và có thể tự cấp data privilege nếu có đủ quyền, nhưng `MANAGE` tự nó không đồng nghĩa đã có `SELECT`. Owner có capability ngầm trên object của mình; owner không tự trở thành owner của mọi object con. `ALL PRIVILEGES` không nên dùng như cách tóm tắt các quyền này.

## 3. Metadata không phải data access

Đặt nhu cầu auditor là: tìm bảng có PII, xem owner/schema/lineage, nhưng không đọc row. Phân tích riêng `BROWSE`, `READ METADATA` và `SELECT`. Ghi rõ mỗi quyền cho thấy loại metadata nào và prerequisite nào theo phiên bản hiện tại. Sau đó thử hai truy vấn: một discovery thành công, một truy vấn data bị từ chối.

Không dùng `SELECT` rộng chỉ để giúp người dùng khám phá. Metadata cũng có thể nhạy cảm; giới hạn `READ METADATA` cho vai trò đáng tin và chỉ trả những trường cần thiết trong báo cáo audit.

## 4. Governed tag cần taxonomy và người chịu trách nhiệm

Thiết lập một taxonomy nhỏ, chẳng hạn `sensitivity = public | internal | confidential`. Nêu:

1. Ai định nghĩa governed tag và giá trị hợp lệ.
2. Ai có quyền assign hoặc sửa tag.
3. Ai được policy tham chiếu tag đó.
4. Cách rà soát bảng mới, tag thiếu và tag bị sửa.

Tag tự do do một team đặt có thể hữu ích cho discovery nhưng **không tự làm thành điều kiện của ABAC**. ABAC dùng governed tags. Tagging là security boundary: người được phép thay tag có thể làm thay đổi policy match.

Governed tags có thể kế thừa qua catalog/schema/table theo quy tắc hiện hành; column tag không tự kế thừa từ table. Tạo fixture có `employee_payroll` được gắn tag ở table, một cột salary thiếu tag trực tiếp và một cột khác có tag riêng. Dự đoán policy match cho từng cột trước khi chạy test.

## 5. Chọn policy theo yêu cầu

| Yêu cầu | Cơ chế nên đánh giá | Ví dụ test |
|---|---|---|
| Nhiều bảng cùng quy tắc theo sensitivity | ABAC row filter/column mask dựa trên governed tags | Bảng mới có tag hợp lệ cũng bị policy kiểm soát |
| Một bảng có ngoại lệ riêng | Table-level row filter/column mask | Bảng khác không bị ảnh hưởng |
| Chỉ cần discover dữ liệu | Metadata privilege như `BROWSE` phù hợp | Metadata đọc được, row query vẫn fail |
| Cần cấp/quản lý quyền object | Privileges/ownership hoặc ABAC grant policy | Kiểm quyền sau khi membership/tag thay đổi |

Row filter loại row khỏi kết quả; column mask thay giá trị cột theo logic. Đây là hai oracle khác nhau. Nếu identity/region không có mapping, xác định fail-closed hay behavior đã được policy phê duyệt; đừng để UDF âm thầm trả về tất cả row.

## 6. Ma trận test bắt buộc

Tối thiểu bao gồm các chiều sau:

| Chiều | Positive case | Negative case |
|---|---|---|
| Principal | Nhóm có membership được duyệt | User ngoài nhóm hoặc membership thu hồi |
| Object | Bảng gắn governed tag hợp lệ | Bảng mới chưa tag / tag tự do |
| Scope | Bảng ở schema áp policy | Bảng ở schema ngoài scope |
| Row | Row thuộc region của analyst | Row region khác, NULL hoặc thiếu mapping |
| Column | Cột không nhạy cảm hiển thị | Salary bị mask, kể cả khi query alias |
| Workspace | Catalog bound đúng workspace | Workspace không bound hoặc binding chỉ đọc |

Ghi expected rows/columns, actual result, principal, workspace, thời điểm và lỗi. Test riêng policy function không chứng minh policy đã gắn vào object; test object bằng compute/identity được hỗ trợ mới kiểm chứng enforcement.

## 7. Đầu ra mini-project

Nộp grants matrix trước/sau; danh sách owners; governed-tag taxonomy và assigners; ABAC/table-level policy map; ít nhất 12 test allow/deny; fixture giả; và ghi chú rõ điều gì chưa chạy trong runtime. Đạt khi toàn bộ expected result khớp, không có catalog-wide read ngoài yêu cầu và bảng mới/missing tag không vô tình mở dữ liệu.

## Tài liệu chính thức

- [Unity Catalog permissions model](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/permissions-concepts)
- [ABAC core concepts](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts)
- [Unity Catalog securable objects](https://docs.databricks.com/aws/en/data-governance/unity-catalog/securable-objects)
- [Control access to sensitive data](https://docs.databricks.com/aws/en/getting-started/starter-journey/data-access-control/)
- [Row filters and column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks)

## When not to use this approach

Do not add an ABAC policy for a small, stable access set when a direct least-privilege grant is easier to audit. Use attributes when policy must scale across changing identities/resources, and test allowed and denied cases under the real principal.
