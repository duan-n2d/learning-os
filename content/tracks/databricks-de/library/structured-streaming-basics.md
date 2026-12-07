---
title: Structured Streaming cơ bản
summary: readStream/writeStream, trigger, checkpoint, output mode, watermark và foreachBatch với Delta.
category: Data Transformation and Modeling
level: intermediate
minutes: 8
order: 4
tags: [structured streaming, checkpoint, trigger, watermark]
---

# Structured Streaming cơ bản

## Mô hình

Structured Streaming coi luồng dữ liệu như một bảng không ngừng được thêm dòng. Bạn viết truy vấn giống batch bằng DataFrame/SQL; Spark chạy nó theo từng **micro-batch** và đảm bảo **exactly-once** khi kết hợp checkpoint và sink idempotent như Delta.

```python
stream = (spark.readStream
            .table("main.bronze.events"))          # Delta cũng là nguồn streaming

query = (stream
    .filter("event_type IS NOT NULL")
    .writeStream
    .option("checkpointLocation", "/Volumes/main/chk/events_silver")
    .trigger(processingTime="1 minute")
    .toTable("main.silver.events"))
```

## Checkpoint

Checkpoint lưu offset đã xử lý và trạng thái của query. Nếu job dừng rồi chạy lại với cùng checkpoint, nó tiếp tục từ chỗ dừng mà không mất hoặc trùng dữ liệu. Mỗi query cần checkpoint riêng. Xoá checkpoint nghĩa là bắt đầu lại từ đầu, có thể xử lý lại toàn bộ nguồn. Thay đổi lớn trong logic stateful thường cần checkpoint mới.

## Trigger

| Trigger | Hành vi |
|---|---|
| Mặc định | Chạy micro-batch kế ngay khi batch trước xong |
| `processingTime="5 minutes"` | Chạy theo chu kỳ |
| `availableNow=True` | Xử lý hết dữ liệu hiện có (có thể nhiều batch) rồi dừng |
| `once=True` | Một batch duy nhất rồi dừng (cũ, nên thay bằng availableNow) |

`availableNow` là mẫu "incremental batch": chạy theo lịch Job, rẻ hơn stream chạy 24/7 mà vẫn nạp đúng dữ liệu mới nhờ checkpoint.

## Output mode

- `append`: chỉ ghi dòng mới (phổ biến nhất).
- `update`: chỉ dòng kết quả thay đổi.
- `complete`: ghi toàn bộ kết quả mỗi batch, dùng với aggregation.

## Watermark và window theo event time

Dữ liệu có thể đến trễ. Watermark cho biết bạn chấp nhận trễ tối đa bao lâu, nhờ đó Spark giữ state hữu hạn.

```python
from pyspark.sql import functions as F

counts = (spark.readStream.table("main.bronze.clicks")
    .withWatermark("event_time", "10 minutes")
    .groupBy(F.window("event_time", "5 minutes"), "page")
    .count())
```

Không có watermark, state của aggregation theo thời gian sẽ lớn dần vô hạn. Với stream-stream join cũng cần watermark và điều kiện thời gian.

## foreachBatch và MERGE

Khi cần upsert vào bảng đích, dùng `foreachBatch` để chạy `MERGE` cho mỗi micro-batch:

```python
def upsert(batch_df, batch_id):
    batch_df.createOrReplaceTempView("updates")
    batch_df.sparkSession.sql("""
        MERGE INTO main.silver.customers t
        USING updates s ON t.id = s.id
        WHEN MATCHED THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *""")

(spark.readStream.table("main.bronze.customers")
   .writeStream
   .foreachBatch(upsert)
   .option("checkpointLocation", "/Volumes/main/chk/customers")
   .start())
```

Batch có thể được chạy lại sau lỗi, nên logic phải idempotent: MERGE theo khoá và dedupe trong batch là đủ.

## Nguồn Delta và thay đổi

Stream đọc bảng Delta giả định nguồn **chỉ append**. Nếu nguồn có UPDATE/DELETE, stream lỗi trừ khi bạn dùng `skipChangeCommits` để bỏ qua các commit đó, hoặc đọc [Change Data Feed](/library/databricks-de/delta-lake-essentials) để xử lý thay đổi tường minh.

## Stream-static join

Join stream với bảng tĩnh (lookup) rất phổ biến; phía tĩnh được đọc lại ở mỗi micro-batch, nên thay đổi của bảng dimension được phản ánh.

## Lỗi hay gặp

- Hai stream dùng chung một checkpoint.
- Quên `checkpointLocation` ở sink không phải table (hoặc kỳ vọng restart mà không có checkpoint).
- Aggregation theo thời gian không có watermark, khiến state phình to.
- Dùng `collect()` hoặc `count()` trên streaming DataFrame (không hợp lệ).

Khi muốn khai báo thay vì tự quản lý các chi tiết này, xem [Lakeflow Declarative Pipelines](/library/databricks-de/lakeflow-declarative-pipelines).

## Worked example

A bounded folder receives 50 known files for a one-time backfill. Use a bounded processing plan with a manifest and explicit completion check if continuous arrival monitoring is not required. For ongoing arrivals, define checkpoint ownership, replay behavior, and sink idempotency first.

## When not to use this approach

Do not use an unbounded streaming query for a finite one-time input when a bounded batch is simpler and has a clear completion point. Conversely, do not treat a recurring arrival source as complete merely because one micro-batch succeeded; define checkpoint, replay, and sink guarantees.
