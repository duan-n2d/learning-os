---
title: Lakeflow Declarative Pipelines
summary: Streaming table, materialized view, expectations, AUTO CDC và chế độ chạy pipeline (trước đây là Delta Live Tables).
category: Jobs and CI/CD
level: intermediate
minutes: 9
order: 1
tags: [lakeflow, dlt, expectations, cdc]
---

# Lakeflow Declarative Pipelines

## Ý tưởng

Thay vì viết từng bước ETL và tự quản lý thứ tự chạy, checkpoint, retry, bạn **khai báo** các dataset và kết quả mong muốn; pipeline tự suy ra đồ thị phụ thuộc, quản lý hạ tầng và xử lý incremental. Sản phẩm này trước đây tên là Delta Live Tables (DLT); khái niệm tương tự, cú pháp Python hiện dùng module `pyspark.pipelines` (thường import là `dp`). Tên và cú pháp có thể thay đổi theo bản phát hành, nên hãy tra tài liệu hiện hành.

## Hai loại dataset chính

- **Streaming table**: xử lý incremental nguồn append-only (file, Kafka, bảng Delta). Mỗi lần update chỉ xử lý dữ liệu mới. Hợp cho bronze và silver.
- **Materialized view**: kết quả truy vấn được lưu và cập nhật (incremental khi có thể). Hợp cho transform, join, aggregate.

```sql
CREATE OR REFRESH STREAMING TABLE bronze_orders AS
SELECT * FROM STREAM read_files('/Volumes/main/raw/orders', format => 'json');

CREATE MATERIALIZED VIEW daily_sales AS
SELECT order_date, SUM(amount) AS revenue
FROM silver_orders
GROUP BY order_date;
```

Phiên bản Python:

```python
from pyspark import pipelines as dp
from pyspark.sql import functions as F

@dp.table
def bronze_orders():
    return (spark.readStream.format("cloudFiles")
            .option("cloudFiles.format", "json")
            .load("/Volumes/main/raw/orders"))

@dp.materialized_view
def daily_sales():
    return (spark.read.table("silver_orders")
            .groupBy("order_date").agg(F.sum("amount").alias("revenue")))
```

Hàm trả streaming DataFrame tạo streaming table; hàm trả batch DataFrame tạo materialized view.

## Expectations

Expectation là ràng buộc chất lượng áp trên từng dòng, kèm hành động khi vi phạm:

| Khai báo | Kết quả |
|---|---|
| `EXPECT (cond)` | Giữ dòng, chỉ ghi metric vi phạm |
| `EXPECT (cond) ON VIOLATION DROP ROW` | Loại dòng, pipeline tiếp tục |
| `EXPECT (cond) ON VIOLATION FAIL UPDATE` | Dừng update, rollback |

```sql
CREATE OR REFRESH STREAMING TABLE silver_orders (
  CONSTRAINT valid_id    EXPECT (order_id IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT positive    EXPECT (amount >= 0) ON VIOLATION FAIL UPDATE,
  CONSTRAINT has_country EXPECT (country IS NOT NULL)
) AS
SELECT * FROM STREAM(bronze_orders);
```

Số liệu pass/fail được ghi vào **event log** và hiển thị trên UI, truy vấn bằng `event_log()`.

## Xử lý CDC

Với nguồn thay đổi (insert, update, delete), dùng `AUTO CDC INTO` (trước đây `APPLY CHANGES INTO`). Bạn khai báo khoá, cột thứ tự `SEQUENCE BY` để xử lý bản ghi đến trễ, điều kiện xoá và kiểu SCD.

```sql
CREATE OR REFRESH STREAMING TABLE customers;

CREATE FLOW customers_cdc AS AUTO CDC INTO customers
FROM STREAM(customers_feed)
KEYS (customer_id)
APPLY AS DELETE WHEN op = 'DELETE'
SEQUENCE BY seq_ts
STORED AS SCD TYPE 2;
```

SCD Type 1 ghi đè giá trị; Type 2 giữ lịch sử với `__START_AT` và `__END_AT`.

## Chạy pipeline

- **Triggered**: chạy một update rồi dừng, theo lịch hoặc thủ công. Rẻ hơn khi độ tươi vài giờ là đủ.
- **Continuous**: chạy liên tục, độ trễ thấp, chi phí cao hơn.
- **Hành vi chạy**: update chạy thủ công từ UI/editor (pipeline triggered) tái sử dụng compute và tắt retry để lặp nhanh, trước đây gọi là development mode; update chạy bởi Job/API và mọi pipeline continuous tự retry và khởi động lại compute khi có lỗi có thể khôi phục, tương ứng production mode cũ.
- **Refresh vs full refresh**: refresh thường chỉ xử lý dữ liệu mới; full refresh tính lại từ đầu (với streaming table là xoá checkpoint và xử lý lại toàn bộ nguồn).

Pipeline có thể chạy trên serverless compute, và kết quả được publish vào catalog/schema đích trong Unity Catalog nên dùng được quyền và lineage chuẩn.

## Điểm hay bị hỏi

1. Streaming table hay materialized view cho từng tình huống?
2. Expectation nào giữ dòng, loại dòng hay dừng update?
3. Vì sao cần `SEQUENCE BY` trong CDC?
4. Khác nhau giữa triggered và continuous.

Xem thêm [Auto Loader và COPY INTO](/library/databricks-de/auto-loader-and-copy-into) cho nguồn bronze và [Jobs và Workflows](/library/databricks-de/jobs-and-workflows) để biết cách lên lịch pipeline cùng các task khác.

## When not to use this approach

Do not select a declarative pipeline solely because it is the branded default. If the workload requires unsupported control flow, external side effects, or custom orchestration, compare a job-based design and state what the declarative model cannot express cleanly.

## Worked example

A raw event table feeds a cleaned table with a schema expectation and a downstream aggregate. Define input contract and quarantine behavior, then compare accepted/rejected counts; a pipeline marked successful is not a substitute for checking output measures.
