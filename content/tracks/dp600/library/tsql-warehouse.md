---
title: T-SQL trong Fabric Warehouse
summary: Những gì được và không được hỗ trợ trong Warehouse và SQL analytics endpoint, CTAS, COPY INTO, constraints, time travel, clone, bảo mật.
category: Prepare data
level: intermediate
minutes: 10
order: 5
tags: [t-sql, warehouse, ctas, copy into]
---

# T-SQL trong Fabric Warehouse

Fabric Warehouse là kho dữ liệu T-SQL lưu Delta Parquet trong OneLake, engine phân tán, không cần chọn distribution hay quản lý index. Bài này tóm tắt các điểm hay bị hỏi: **cái gì dùng được, cái gì không**.

## Warehouse và SQL analytics endpoint

| Khả năng | Warehouse | SQL analytics endpoint (lakehouse) |
| --- | --- | --- |
| SELECT | Có | Có |
| INSERT/UPDATE/DELETE/MERGE | Có | Không (ghi qua Spark, pipeline, dataflow) |
| CREATE TABLE | Có | Không |
| Tạo view, function, stored procedure | Có | Có |
| Multi-table transaction | Có (snapshot isolation) | Không áp dụng |

## Được hỗ trợ

- Tables, views, stored procedures, functions, schemas, permissions và roles.
- `MERGE`, `TRUNCATE TABLE`, `#temp` table theo session, identity column.
- CTE chuẩn và tuần tự (nested CTE là preview), `GROUP BY ALL`, `ORDER BY ALL`, `QUALIFY`.
- Cross-database query trong cùng workspace bằng tên ba phần.
- Time travel, zero-copy clone, warehouse snapshot.

## Không được hỗ trợ (theo T-SQL surface area)

- Trigger, synonym, materialized view, recursive query.
- `CREATE USER`, `SET ROWCOUNT`, `SET TRANSACTION ISOLATION LEVEL`, `FOR XML`.
- `BULK LOAD` (bcp là preview), thống kê nhiều cột tạo tay, kiểu `vector`. Riêng lệnh `BULK INSERT` vẫn dùng được để tương thích với code cũ; code mới nên dùng `COPY INTO`.

## Ràng buộc: NOT ENFORCED

```sql
ALTER TABLE dbo.dim_customer
  ADD CONSTRAINT pk_cust PRIMARY KEY NONCLUSTERED (CustomerKey) NOT ENFORCED;
```

Primary key, unique và foreign key chỉ được tạo với `NOT ENFORCED`: engine **không kiểm tra**, chỉ lưu metadata. ETL phải tự bảo đảm duy nhất và tính toàn vẹn tham chiếu.

## Kiểu dữ liệu

Hỗ trợ: bit, smallint, int, bigint, decimal/numeric, float, real, date, time, datetime2 (tối đa 6 chữ số thập phân), char, varchar (và varchar(max) tới 16 MB), varbinary, uniqueidentifier (có lưu ý). **Không** hỗ trợ: nchar/nvarchar, datetime/smalldatetime, datetimeoffset, money, tinyint, text/ntext, image, json, xml, geography/geometry. Dùng varchar với collation UTF-8 (mặc định `Latin1_General_100_BIN2_UTF8`) cho Unicode.

## Nạp dữ liệu

```sql
-- Nạp bulk từ ADLS Gen2
COPY INTO dbo.stage_orders
FROM 'https://account.dfs.core.windows.net/raw/orders/*.parquet'
WITH (FILE_TYPE = 'PARQUET');

-- Biến đổi theo lô bằng CTAS
CREATE TABLE gold.fact_sales AS
SELECT d.DateKey, p.ProductKey, SUM(s.Amount) AS Amount
FROM silver.sales s
JOIN gold.dim_date d    ON s.OrderDate = d.[Date]
JOIN gold.dim_product p ON s.ProductId = p.ProductId
GROUP BY d.DateKey, p.ProductKey;
```

Các đường nạp khác: pipeline Copy, Dataflow Gen2, INSERT...SELECT từ lakehouse, mirroring. Xem [Dataflows vs pipelines vs notebooks](/library/dp600/dataflows-pipelines-notebooks).

## Xử lý trùng và null

```sql
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY CustomerId ORDER BY UpdatedAt DESC) AS rn
  FROM silver.customer
)
SELECT CustomerId, COALESCE(Phone, 'N/A') AS Phone, UpdatedAt
FROM ranked WHERE rn = 1;
```

## Time travel và clone

```sql
SELECT * FROM dbo.fact_sales OPTION (FOR TIMESTAMP AS OF '2026-11-01T00:00:00');
CREATE TABLE dbo.fact_sales_test AS CLONE OF dbo.fact_sales;
```

Time travel dùng UTC, tối đa 3 chữ số phần giây, retention cấu hình 1 đến 120 ngày (mặc định 30). Mọi workspace role (kể cả Viewer) truy vấn được; RLS, CLS, DDM vẫn áp. Clone chỉ sao chép metadata, không nhân đôi dữ liệu.

## Bảo mật

- **RLS**: inline TVF + `CREATE SECURITY POLICY` (filter/block predicate).
- **CLS**: `GRANT SELECT` trên từng cột hoặc `DENY`.
- **Dynamic data masking**: che giá trị, chỉ là lớp trình bày. Chi tiết ở [RLS, OLS, CLS](/library/dp600/rls-ols-cls).

## Hiệu năng

Thống kê một cột được tạo tự động. Dùng `queryinsights.*` (ví dụ `exec_requests_history`, `long_running_queries`) để tìm truy vấn chậm; xem [Performance tuning](/library/dp600/performance-tuning).

## Sai lầm thường gặp

- Tin rằng PRIMARY KEY làm Warehouse từ chối dòng trùng.
- Dùng nvarchar hoặc datetime khi tạo bảng.
- Dùng trigger hoặc materialized view.
- Mong ghi dữ liệu bằng T-SQL trên SQL analytics endpoint của lakehouse.

## Mẹo làm bài

Khi đề liệt kê tính năng và hỏi cái nào "không được hỗ trợ", ưu tiên chọn trigger, materialized view, recursive query hoặc enforced key. Với "cập nhật nhiều bảng trong một transaction", chọn Warehouse.
