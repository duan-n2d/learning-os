---
title: Auto Loader và COPY INTO
summary: Hai cách nạp file incremental vào Delta, schema evolution, rescued data, trigger và khi nào chọn cái nào.
category: Data Ingestion and Loading
level: beginner
minutes: 9
order: 1
tags: [auto loader, copy into, ingestion, schema]
---

# Auto Loader và COPY INTO

## Bài toán

Dữ liệu thô thường đến dưới dạng file (JSON, CSV, Parquet) rơi vào cloud storage hoặc volume. Bạn cần nạp **chỉ file mới**, đúng một lần, chịu được lỗi và thay đổi schema. Databricks có hai công cụ chính: **Auto Loader** và **COPY INTO**; cách khai báo hiện đại bằng SQL là **streaming table** với `read_files`.

## Auto Loader

Auto Loader là nguồn streaming có tên `cloudFiles`. Nó phát hiện file mới và ghi nhớ file đã xử lý trong checkpoint.

```python
(spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", "/Volumes/main/raw/chk/orders_schema")
    .load("/Volumes/main/raw/landing/orders/")
  .writeStream
    .option("checkpointLocation", "/Volumes/main/raw/chk/orders")
    .trigger(availableNow=True)
    .toTable("main.bronze.orders"))
```

Điểm cần nhớ:

- `schemaLocation` lưu schema đã suy luận và lịch sử evolution; `checkpointLocation` lưu tiến độ stream.
- Hai chế độ phát hiện file: **directory listing** (mặc định, đơn giản) và **file notification** (`cloudFiles.useNotifications`, dùng sự kiện cloud, hợp thư mục rất lớn).
- `trigger(availableNow=True)` xử lý hết file hiện có rồi dừng, thích hợp để chạy theo lịch Job và tiết kiệm chi phí. Bỏ trigger thì stream chạy liên tục.

## Schema inference và evolution

JSON và CSV mặc định được suy ra thành `STRING`. Bật `cloudFiles.inferColumnTypes = true` để có kiểu thật, hoặc ép một vài cột bằng `cloudFiles.schemaHints`.

Khi xuất hiện cột mới, hành vi phụ thuộc `cloudFiles.schemaEvolutionMode`:

| Mode | Hành vi |
|---|---|
| `addNewColumns` | Stream dừng một lần, cập nhật schema, restart là chạy tiếp (mặc định khi không cho schema) |
| `rescue` | Giữ schema, cột mới nằm trong `_rescued_data` |
| `failOnNewColumns` | Stream lỗi cho tới khi bạn sửa |
| `none` | Bỏ qua cột mới |

Cột `_rescued_data` chứa dữ liệu không khớp schema (cột thừa, sai kiểu), giúp không mất dữ liệu. Muốn biết dòng đến từ file nào, chọn `_metadata.file_path`.

```python
df = (spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("header", "true")
        .option("cloudFiles.inferColumnTypes", "true")
        .option("cloudFiles.schemaLocation", schema_path)
        .load(src)
        .select("*", "_metadata.file_path"))
```

## COPY INTO

COPY INTO là lệnh SQL nạp file vào bảng Delta, **idempotent**: file đã nạp sẽ bị bỏ qua khi chạy lại.

```sql
COPY INTO main.bronze.events
FROM '/Volumes/main/raw/landing/events'
FILEFORMAT = JSON
FORMAT_OPTIONS ('inferSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');
```

Dùng `COPY_OPTIONS ('force' = 'true')` mới nạp lại file cũ, và điều đó có thể sinh dữ liệu trùng. Có thể `SELECT` từ nguồn để chọn/ép kiểu ngay lúc nạp.

## read_files và streaming table

`read_files` là table-valued function đọc file trực tiếp bằng SQL:

```sql
SELECT * FROM read_files('/Volumes/main/raw/landing/', format => 'json');

CREATE OR REFRESH STREAMING TABLE main.bronze.orders AS
SELECT * FROM STREAM read_files('/Volumes/main/raw/landing/orders', format => 'json');
```

Streaming table dùng Auto Loader bên dưới và mỗi lần refresh chỉ xử lý file mới.

## Chọn cái nào?

- **Auto Loader / streaming table**: hàng triệu file, cần schema evolution và rescued data, muốn khả năng mở rộng. Đây là lựa chọn khuyến nghị cho ingest incremental.
- **COPY INTO**: nguồn nhỏ hơn (cỡ hàng nghìn file), thích SQL thuần, chạy ad-hoc hoặc theo lịch đơn giản.

## Lỗi thường gặp

- Quên `checkpointLocation` hoặc dùng chung checkpoint cho hai stream khác nhau.
- Xoá checkpoint để "chạy lại", làm Auto Loader nạp lại toàn bộ file và sinh trùng.
- Kỳ vọng kiểu số trong CSV mà không bật `inferColumnTypes`.
- Dùng file notification mà không có quyền tạo tài nguyên thông báo trên cloud.

Sau bước nạp, dữ liệu thường đi qua [Lakeflow Declarative Pipelines](/library/databricks-de/lakeflow-declarative-pipelines) hoặc [Structured Streaming](/library/databricks-de/structured-streaming-basics) để biến đổi.

## When not to use this approach

Do not choose a continuously managed discovery pattern for a single, immutable backfill merely because it is newer. A bounded batch with a known file set can be simpler; choose the ingest mode from arrival pattern, replay requirements, schema behavior, and operational ownership.

## Worked example

For a recurring directory that receives new daily files, record the source path, checkpoint, schema policy, and target key before enabling discovery. Replay the same fixture twice and assert the second pass does not duplicate business rows. For a one-time fixed set, compare the explicit file manifest and target count instead of assuming the same pattern is needed.
