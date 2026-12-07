---
title: Unity Catalog essentials
summary: Metastore, namespace ba cấp, GRANT và kế thừa quyền, volume, external location, lineage, row filter và column mask.
category: Governance
level: beginner
minutes: 10
order: 1
tags: [unity catalog, grant, volume, lineage]
---

# Unity Catalog essentials

## Bức tranh tổng quan

Unity Catalog (UC) là lớp quản trị tập trung cho dữ liệu và AI asset trên Databricks. Một **metastore** (thường một cái cho mỗi region) gắn với nhiều workspace, nên quyền, lineage và audit dùng chung cho tất cả. Đối tượng được tổ chức theo cấp bậc:

```
metastore
 └─ catalog
     └─ schema
         ├─ table / view / materialized view
         ├─ volume
         ├─ function
         └─ model
```

Tên đầy đủ là `catalog.schema.table`. Dùng `USE CATALOG` và `USE SCHEMA` để rút gọn.

## Quyền: GRANT, REVOKE và kế thừa

Để đọc `main.sales.orders` người dùng cần **ba** thứ: `USE CATALOG` trên `main`, `USE SCHEMA` trên `main.sales` và `SELECT` trên bảng. Quyền cấp ở cấp cao được kế thừa xuống object con, cả object tạo sau đó.

```sql
GRANT USE CATALOG ON CATALOG main TO `analysts`;
GRANT USE SCHEMA  ON SCHEMA  main.sales TO `analysts`;
GRANT SELECT      ON SCHEMA  main.sales TO `analysts`;   -- kế thừa cho mọi bảng

SHOW GRANTS ON TABLE main.sales.orders;
REVOKE SELECT ON SCHEMA main.sales FROM `analysts`;
```

Nguyên tắc: cấp cho **group** (đồng bộ từ IdP ở cấp account), áp dụng least privilege, và đặt owner của object quan trọng là group hoặc service principal để tránh phụ thuộc cá nhân.

## Managed và external

- **Managed table**: UC quyết định vị trí lưu (managed storage), quản lý vòng đời file. Drop bảng thì dữ liệu bị xoá sau một thời gian, có thể `UNDROP`.
- **External table**: dữ liệu ở đường dẫn do bạn quản lý, được truy cập qua **external location**. Drop bảng chỉ xoá metadata.

**Storage credential** lưu danh tính cloud (IAM role, managed identity). **External location** ghép credential với một đường dẫn và là đối tượng bạn cấp quyền như `READ FILES`, `WRITE FILES`, `CREATE EXTERNAL TABLE`.

## Volume cho dữ liệu phi cấu trúc

Volume quản trị file (CSV, ảnh, PDF, checkpoint...) với đường dẫn `/Volumes/<catalog>/<schema>/<volume>/...`. Có managed volume và external volume. Quyền chính là `READ VOLUME` và `WRITE VOLUME`.

```sql
CREATE VOLUME main.raw.landing;
GRANT READ VOLUME ON VOLUME main.raw.landing TO `analysts`;
```

```python
files = dbutils.fs.ls("/Volumes/main/raw/landing/")
```

Volume được ưu tiên hơn DBFS root và mount vì có governance, audit và lineage.

## Bảo vệ dữ liệu nhạy cảm

**Row filter** là hàm trả `BOOLEAN` gắn vào bảng để ẩn dòng; **column mask** là hàm đổi giá trị cột theo người xem.

```sql
CREATE FUNCTION main.gov.mask_email(email STRING)
  RETURN CASE WHEN is_account_group_member('pii-readers') THEN email
              ELSE '***@***' END;

ALTER TABLE main.sales.customers
  ALTER COLUMN email SET MASK main.gov.mask_email;
```

Dynamic view là cách cũ hơn cho mục tiêu tương tự. Bạn cũng có thể gắn **tag** (`pii = true`) để phân loại.

## Lineage, audit và system tables

UC tự thu thập lineage mức bảng và mức cột cho truy vấn chạy trên compute hỗ trợ UC. Xem trong Catalog Explorer hoặc truy vấn `system.access.table_lineage` và `system.access.column_lineage`. Bảng `system.access.audit` ghi audit log; `system.billing.usage` ghi mức dùng DBU. Cần được cấp quyền mới truy vấn được system table.

## Chia sẻ dữ liệu

**Delta Sharing** chia sẻ dữ liệu live, read-only, không sao chép, với người nhận ngoài hoặc trong Databricks. Provider tạo `SHARE`, thêm bảng, rồi cấp cho `RECIPIENT`. Open sharing dùng credential cho người nhận không có Databricks; Databricks-to-Databricks yêu cầu người nhận có workspace gắn UC. Ngoài ra **Lakehouse Federation** cho phép query cơ sở dữ liệu ngoài qua connection mà không ingest.

## Những nhầm lẫn hay gặp

| Nhầm | Đúng |
|---|---|
| Chỉ `SELECT` là đủ query bảng | Cần thêm `USE CATALOG` và `USE SCHEMA` |
| Group cục bộ workspace cấp quyền UC | Dùng group cấp account |
| `PRIMARY KEY` được enforce | Chỉ mang tính thông tin; `NOT NULL`/`CHECK` mới enforce |
| Hive metastore là một phần của UC | Là catalog legacy `hive_metastore`, quyền yếu hơn |

Xem thêm bài [Delta Lake essentials](/library/databricks-de/delta-lake-essentials) cho phần bảng và [Medallion architecture](/library/databricks-de/medallion-architecture) để biết cách bố trí catalog và schema theo lớp dữ liệu.

## When not to use this approach

Do not treat a tag, owner label, or discoverable catalog entry as an access grant. Test effective privileges of the execution identity, including namespace prerequisites and object-level permissions; a governance label and authorization policy are different things.

## Worked example

A service principal can see a catalog in search but cannot select its table. Check USE CATALOG, USE SCHEMA, and the required table privilege under that principal, then run both an allowed read and a denied read to verify the boundary.
