---
title: Delta Lake essentials
summary: Transaction log, time travel, bảo trì bằng OPTIMIZE/VACUUM, clustering, MERGE, Change Data Feed và constraint.
category: Data Transformation and Modeling
level: beginner
minutes: 10
order: 1
concepts: [data/delta-lake, data/lakehouse]
tags: [delta, merge, time travel, optimize]
---

# Delta Lake essentials

## Delta là gì

Delta Lake là lớp lưu trữ mã nguồn mở đặt trên object storage: dữ liệu nằm trong các file Parquet, còn **transaction log** (`_delta_log`) là nguồn sự thật cho biết file nào thuộc version nào. Mỗi lần ghi là một commit JSON mới; định kỳ có checkpoint Parquet để đọc trạng thái nhanh. Nhờ log, Delta có ACID, time travel, schema enforcement và đọc/ghi đồng thời an toàn nhờ optimistic concurrency.

## Xem lịch sử và time travel

```sql
DESCRIBE HISTORY main.sales.orders;          -- version, user, operation, metrics
DESCRIBE DETAIL  main.sales.orders;          -- location, numFiles, sizeInBytes

SELECT * FROM main.sales.orders VERSION AS OF 12;
SELECT * FROM main.sales.orders TIMESTAMP AS OF '2025-03-01';

RESTORE TABLE main.sales.orders TO VERSION AS OF 12;
```

`RESTORE` tạo một commit mới đưa dữ liệu về trạng thái cũ, không xoá lịch sử. Nó sẽ lỗi nếu file của version đó đã bị `VACUUM`.

## Bảo trì: OPTIMIZE và VACUUM

- `OPTIMIZE` gộp nhiều file nhỏ thành file lớn hơn, giảm chi phí đọc. Nó là thao tác ghi, tạo commit mới nhưng không đổi dữ liệu logic.
- `VACUUM` xoá vật lý file không còn được version hiện tại tham chiếu và cũ hơn ngưỡng retention (mặc định 7 ngày). Sau đó bạn không time travel được về version cần những file ấy.
- `VACUUM ... DRY RUN` chỉ liệt kê file sẽ bị xoá.

```sql
OPTIMIZE main.sales.orders;
VACUUM main.sales.orders DRY RUN;
VACUUM main.sales.orders;   -- retention mặc định 168 giờ
```

Với bảng managed trong Unity Catalog, **predictive optimization** có thể tự chạy các thao tác này thay bạn.

## Tổ chức dữ liệu: partition, Z-ORDER, liquid clustering

Partition truyền thống chỉ hợp với cột có cardinality thấp. `ZORDER BY` đồng vị trí dữ liệu theo cột hay lọc để data skipping hiệu quả hơn. **Liquid clustering** là cách hiện đại và linh hoạt: khai báo `CLUSTER BY`, đổi cột sau này mà không viết lại toàn bộ dữ liệu cũ, và không dùng chung với partition hay Z-ORDER.

```sql
CREATE TABLE main.sales.events (id BIGINT, ts TIMESTAMP, country STRING)
CLUSTER BY (country, ts);

ALTER TABLE main.sales.events CLUSTER BY (id);
OPTIMIZE main.sales.events;
```

## MERGE INTO

MERGE cho phép upsert và xoá theo điều kiện trong một transaction:

```sql
MERGE INTO main.silver.customers AS t
USING updates AS s
  ON t.customer_id = s.customer_id
WHEN MATCHED AND s.op = 'DELETE' THEN DELETE
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

Lỗi kinh điển: nguồn có nhiều dòng cùng khoá khớp một dòng đích, khiến MERGE báo lỗi. Hãy dedupe nguồn trước (ví dụ giữ bản ghi mới nhất bằng `row_number()`). Mệnh đề `WHEN NOT MATCHED BY SOURCE` xử lý dòng chỉ tồn tại ở đích.

## Change Data Feed

Bật CDF để đọc các thay đổi mức dòng:

```sql
ALTER TABLE main.sales.orders
SET TBLPROPERTIES (delta.enableChangeDataFeed = true);

SELECT * FROM table_changes('main.sales.orders', 5, 8);
```

Kết quả có thêm `_change_type` (`insert`, `update_preimage`, `update_postimage`, `delete`), `_commit_version`, `_commit_timestamp`. CDF chỉ ghi nhận từ lúc bật, nên không thay thế được lịch sử trước đó.

## Constraint và chất lượng

`NOT NULL` và `CHECK` được enforce khi ghi: vi phạm thì cả transaction thất bại. `PRIMARY KEY` và `FOREIGN KEY` chỉ mang tính thông tin.

```sql
ALTER TABLE main.sales.orders ADD CONSTRAINT positive_qty CHECK (quantity > 0);
```

## Schema enforcement và evolution

Mặc định Delta từ chối ghi dữ liệu sai schema. Muốn thêm cột mới khi append, dùng `mergeSchema`:

```python
(df.write.format("delta")
   .mode("append")
   .option("mergeSchema", "true")
   .saveAsTable("main.sales.orders"))
```

Còn `overwriteSchema` (đi cùng `mode("overwrite")`) thay hẳn schema.

## Bảng managed và external

Managed table do Unity Catalog quản lý vị trí và vòng đời file; `DROP TABLE` sẽ xoá dữ liệu sau thời gian giữ (có thể `UNDROP`). External table trỏ tới đường dẫn bạn sở hữu; `DROP` chỉ xoá metadata.

## Lỗi hay gặp

- Rút ngắn retention rồi `VACUUM` làm stream hoặc reader chạy lâu hỏng.
- Nhầm `INSERT OVERWRITE` (thay dữ liệu, giữ schema) và `CREATE OR REPLACE TABLE` (thay cả định nghĩa).
- Kỳ vọng CDF ghi lại thay đổi trước khi bật.

Tiếp theo, xem [Unity Catalog essentials](/library/databricks-de/unity-catalog-essentials) để biết cách quản trị các bảng này.

## Worked example

Suppose a merge updates 20 customer keys and inserts 3 new keys. Record source-key uniqueness, target version before the write, changed-key set, and resulting table version. Verify the 23 intended keys and inspect history; a successful statement alone does not prove the business result.

## When not to use this approach

Do not use table history or time travel as a long-term backup, and do not choose Delta solely because the name is familiar. For a retention-sensitive recovery, verify required log/data retention and the available restore process before changing production state.
