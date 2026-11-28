---
title: RLS, OLS, CLS và OneLake security
summary: Phân biệt row-level, column-level, object-level security trong Warehouse và semantic model, dynamic RLS, masking và OneLake data access roles.
category: Maintain
level: advanced
minutes: 10
order: 3
tags: [rls, ols, cls, security, onelake security, ddm]
---

# RLS, OLS, CLS và OneLake security

Dữ liệu có thể được tiêu thụ qua nhiều đường: T-SQL, DAX qua semantic model, Spark/OneLake file. **Mỗi đường có lớp bảo mật riêng**; một lỗi phổ biến là chỉ bảo vệ một đường và để hở đường khác.

## Bản đồ nhanh

| Mục tiêu | Ở Warehouse / SQL endpoint | Ở semantic model | Ở OneLake file |
| --- | --- | --- | --- |
| Lọc dòng (RLS) | SECURITY POLICY + predicate | Role với DAX filter | OneLake security (row-level) |
| Ẩn cột (CLS) | GRANT/DENY SELECT cột | OLS trên cột | OneLake security (column-level) |
| Ẩn bảng | Quyền trên đối tượng | OLS trên bảng | Quyền theo thư mục/bảng |
| Che giá trị | Dynamic data masking | (không có) | (không có) |

## RLS ở Warehouse và SQL endpoint

```sql
CREATE SCHEMA sec;
GO
CREATE FUNCTION sec.fn_region_filter(@Region AS varchar(20))
RETURNS TABLE WITH SCHEMABINDING AS
RETURN SELECT 1 AS allowed
       WHERE @Region = USER_NAME() OR USER_NAME() = 'manager@contoso.com';
GO
CREATE SECURITY POLICY sec.RegionPolicy
  ADD FILTER PREDICATE sec.fn_region_filter(Region) ON dbo.sales
  WITH (STATE = ON);
```

Áp cho truy vấn T-SQL (kể cả qua view). Không chặn người đọc file trực tiếp qua OneLake/Spark (ReadAll).

## CLS và dynamic data masking

```sql
GRANT SELECT ON dbo.dim_customer (CustomerKey, Name, Country) TO [analyst@contoso.com];  -- không có cột Salary
ALTER TABLE dbo.dim_customer ALTER COLUMN Email ADD MASKED WITH (FUNCTION = 'email()');
```

CLS **ẩn hẳn** cột (truy vấn cột bị từ chối). Dynamic data masking **che giá trị** khi hiển thị (user vẫn thấy cột); người có quyền UNMASK thấy nguyên bản. DDM không phải ranh giới bảo mật cứng.

## RLS trong semantic model

1. Tạo **role** và đặt **DAX filter** trên bảng.
2. Gán thành viên (user hoặc group Entra) cho role trong service.
3. Kiểm tra bằng *View as* ở Desktop hoặc *Test as role* ở service.

```dax
-- Role "RegionSales" trên bảng 'Sales Territory'
[Email] = USERPRINCIPALNAME ()

-- Dynamic RLS qua bảng ánh xạ UserRegion
'Region'[Region] IN
    SELECTCOLUMNS ( FILTER ( 'UserRegion', 'UserRegion'[UPN] = USERPRINCIPALNAME () ), "r", 'UserRegion'[Region] )
```

Điểm cần nhớ:
- RLS chỉ áp cho **Viewer** và người chỉ có quyền Read/Build trên model. Người có quyền ghi (Admin, Member, Contributor) trên workspace chứa model **bỏ qua** RLS.
- Filter lan truyền theo quan hệ từ dimension sang fact (hướng lọc đơn).
- `USERPRINCIPALNAME()` ổn định hơn `USERNAME()`.
- Service principal không thể là thành viên role RLS/OLS.
- Với XMLA, role chỉ có quyền Read; các quyền khác từ mô hình bảo mật Power BI.

## OLS

Object-level security ẩn **bảng hoặc cột** (kèm metadata) khỏi một role. Người bị hạn chế không thấy đối tượng trong field list và truy vấn tới nó thất bại. Cấu hình qua Tabular Editor/TOM, không có UI gốc trong Desktop. Hợp với CLS trong semantic model. Xem [XMLA endpoint và external tools](/library/dp600/xmla-external-tools).

## Direct Lake và bảo mật

| | Direct Lake on OneLake | Direct Lake on SQL endpoint |
| --- | --- | --- |
| SQL RLS/CLS của endpoint | Không áp (đọc file Delta) | Có, nhưng gây fallback DirectQuery hoặc lỗi nếu tắt fallback |
| Semantic model RLS/OLS | Dùng được, khuyến nghị fixed identity | Dùng được, khuyến nghị fixed identity |

Quy tắc an toàn: khi dùng Direct Lake on OneLake, **đặt bảo mật trong semantic model** (RLS/OLS) và dùng fixed identity cloud connection. Xem [Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake).

## OneLake security (data access roles)

OneLake data access roles giới hạn quyền đọc theo **thư mục hoặc bảng** trong lakehouse, và có thể kèm lọc dòng/cột; áp khi truy cập qua OneLake API và các engine tích hợp. Dùng khi cần bảo vệ lớp file mà role workspace và item permission không chi tiết đủ. Xem [Workspace roles và item permissions](/library/dp600/workspace-roles-item-permissions).

## Chọn công cụ theo tình huống

1. *Viewer chỉ thấy dòng khu vực mình khi truy vấn T-SQL warehouse.* RLS bằng security policy.
2. *Ẩn cột Salary khỏi nhóm trong báo cáo Power BI.* OLS trên cột.
3. *Che email thành dạng aXXX@XXXX.com cho analyst.* Dynamic data masking.
4. *Nhóm chỉ đọc hai thư mục của lakehouse bằng Spark.* OneLake data access roles.
5. *Mỗi người quản lý chỉ thấy cửa hàng của mình, danh sách thay đổi thường xuyên.* Dynamic RLS với bảng ánh xạ.

## Sai lầm thường gặp

1. Dựa vào RLS của semantic model để bảo vệ truy vấn T-SQL (hai lớp khác nhau).
2. Dựa vào SQL RLS cho Direct Lake on OneLake.
3. Test RLS bằng tài khoản Admin/Contributor và kết luận "RLS không chạy".
4. Dùng perspective hoặc ẩn cột như một biện pháp bảo mật.
5. Cấp ReadAll rồi mong RLS endpoint vẫn bảo vệ file.

## Mẹo làm bài

Xác định **đường truy cập** (T-SQL, DAX, file) rồi chọn lớp bảo mật tương ứng. "Ẩn khỏi field list" là OLS. "Che một phần giá trị" là masking. "Người có quyền ghi vẫn thấy mọi dữ liệu" là hệ quả của việc RLS không áp cho role ghi.
