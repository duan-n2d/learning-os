---
title: Medallion architecture
summary: Bronze, silver, gold là gì, mỗi lớp xử lý gì, bố trí catalog/schema và các quyết định thiết kế thường gặp.
category: Platform
level: beginner
minutes: 7
order: 2
tags: [medallion, bronze, silver, gold, lakehouse]
---

# Medallion architecture

## Ý tưởng

Medallion architecture là mẫu thiết kế dữ liệu trong lakehouse: dữ liệu đi qua ba lớp, chất lượng và mức đã xử lý tăng dần. Mục tiêu là tách mối quan tâm: ingest tin cậy, làm sạch có kiểm soát, và phục vụ nghiệp vụ nhanh. Mẫu này là hướng dẫn thiết kế, không phải tính năng bắt buộc của Databricks.

| Lớp | Nội dung | Người dùng chính |
|---|---|---|
| **Bronze** | Dữ liệu thô, giữ nguyên cấu trúc nguồn, thêm metadata nạp (thời gian, tên file) | Data engineer |
| **Silver** | Đã làm sạch, dedupe, chuẩn hoá kiểu, join, áp expectation | Engineer, analyst, DS |
| **Gold** | Tổng hợp theo nghiệp vụ, mô hình dimensional, feature, sẵn cho BI/ML | Analyst, BI, ứng dụng |

## Bronze: nạp và giữ nguyên

Bronze nên **append-only** và giữ dữ liệu thô gần nguyên trạng để có thể replay khi logic hạ nguồn đổi hoặc phát hiện lỗi. Thường dùng Auto Loader hoặc streaming table.

```sql
CREATE OR REFRESH STREAMING TABLE main.bronze.orders AS
SELECT *, _metadata.file_path AS source_file, current_timestamp() AS ingested_at
FROM STREAM read_files('/Volumes/main/raw/orders', format => 'json');
```

Nếu schema nguồn thay đổi, `_rescued_data` giúp không mất dữ liệu. Không nên lọc quá mạnh ở bronze.

## Silver: làm sạch và chuẩn hoá

Tại silver bạn ép kiểu, loại trùng, xử lý null, chuẩn hoá tên cột, join với bảng tham chiếu và kiểm tra chất lượng.

```sql
CREATE OR REFRESH STREAMING TABLE main.silver.orders (
  CONSTRAINT valid_id EXPECT (order_id IS NOT NULL) ON VIOLATION DROP ROW
) AS
SELECT CAST(order_id AS BIGINT) AS order_id,
       CAST(amount AS DECIMAL(12,2)) AS amount,
       to_date(order_ts) AS order_date,
       customer_id
FROM STREAM(main.bronze.orders);
```

Nếu nguồn là CDC, dùng `AUTO CDC INTO` hoặc `MERGE` để silver phản ánh trạng thái hiện tại của từng khoá.

## Gold: phục vụ nghiệp vụ

Gold chứa bảng tổng hợp hoặc mô hình star schema cho dashboard và báo cáo. Materialized view rất hợp vì được cập nhật incremental khi có thể.

```sql
CREATE MATERIALIZED VIEW main.gold.daily_revenue AS
SELECT order_date, SUM(amount) AS revenue, COUNT(*) AS orders
FROM main.silver.orders
GROUP BY order_date;
```

## Bố trí trong Unity Catalog

Có hai cách phổ biến:

1. **Catalog theo môi trường, schema theo lớp**: `prod.bronze`, `prod.silver`, `prod.gold`.
2. **Catalog theo lớp hoặc theo domain**: `bronze.sales`, `silver.sales`, `gold.sales`.

Quyền được cấp theo lớp: engineer ghi bronze/silver, analyst chỉ có `SELECT` trên gold. Nhờ quyền kế thừa, `GRANT SELECT ON SCHEMA prod.gold` là đủ cho cả bảng tương lai.

## Quyết định thiết kế

- **Batch hay streaming?** Dùng streaming table và `availableNow` cho incremental theo lịch; continuous chỉ khi cần độ trễ thấp.
- **Silver có cần lưu lịch sử?** Nếu cần, dùng SCD Type 2 ở silver.
- **Khi logic bị lỗi?** Nhờ bronze giữ dữ liệu thô, bạn full refresh silver và gold mà không phải gọi lại nguồn.
- **Chất lượng ở đâu?** Expectation ở ranh giới bronze sang silver; constraint `CHECK` ở bảng Delta.

## Lỗi thiết kế hay gặp

- Biến đổi mạnh ngay ở bronze khiến mất khả năng replay.
- Để analyst query bronze trực tiếp rồi mỗi người tự dedupe một kiểu.
- Gold phụ thuộc trực tiếp bronze, bỏ qua silver nên logic chất lượng bị lặp.
- Không đặt tên rõ ràng hoặc tách quyền theo lớp.

Đọc thêm [Delta Lake essentials](/library/databricks-de/delta-lake-essentials) cho bảo trì bảng và [Lakeflow Declarative Pipelines](/library/databricks-de/lakeflow-declarative-pipelines) để dựng cả ba lớp trong một pipeline.

## When not to use this approach

Do not create three physical copies of every small source just to satisfy a diagram. A layer is useful when it has a distinct contract, quality boundary, access policy, or recovery purpose; otherwise document the simpler design and trade-offs.

## Worked example

For order events, retain landed source unchanged, normalize types and quarantine invalid order IDs in the cleaned layer, then publish daily revenue at a stated grain. Test accepted + quarantined + excluded rows against raw input.
