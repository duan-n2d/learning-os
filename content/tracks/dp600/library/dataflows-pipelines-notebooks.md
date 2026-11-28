---
title: Dataflows Gen2, pipelines và notebooks
summary: So sánh ba công cụ nạp và biến đổi dữ liệu của Fabric, cùng mirroring, Copy job và các mẫu thiết kế thường gặp.
category: Prepare data
level: intermediate
minutes: 9
order: 3
tags: [dataflow, pipeline, notebook, mirroring, ingestion]
---

# Dataflows Gen2, pipelines và notebooks

Fabric có nhiều cách đưa dữ liệu vào OneLake. Đề thi yêu cầu bạn chọn công cụ hợp với kỹ năng nhóm, khối lượng và mức độ biến đổi.

## Ba công cụ chính

| Công cụ | Vai trò | Kỹ năng | Khối lượng | Biến đổi |
| --- | --- | --- | --- | --- |
| Dataflow Gen2 | ETL low-code bằng Power Query | Analyst, citizen developer | Nhỏ đến vừa (lớn nếu dùng staging, Fast Copy) | Nhiều, trực quan, 300+ connector |
| Pipeline | Orchestration + Copy activity | Data engineer | Rất lớn (Copy tối ưu) | Ít, chủ yếu sao chép, điều phối |
| Notebook (Spark) | Code PySpark/SQL/Scala | Data engineer, data scientist | Rất lớn | Không giới hạn, kể cả ML |

Quy tắc chọn nhanh:
- Cần sao chép khối lượng lớn, ít biến đổi: **Copy activity** (hoặc **Copy job** cho copy tăng dần, nhiều bảng).
- Cần biến đổi trực quan, người dùng không code: **Dataflow Gen2**.
- Cần logic phức tạp, dữ liệu lớn, ML, kiểm soát code: **Notebook**.
- Cần điều phối nhiều bước theo lịch/sự kiện: **Pipeline** gọi dataflow, notebook, stored procedure.

## Dataflow Gen2

Dataflow Gen2 chạy Power Query Online và ghi vào **destination**: lakehouse, warehouse, KQL database, Azure SQL, và một số đích khác. Update method là Append hoặc Replace.

- **Staging**: dữ liệu được ghi tạm rồi xử lý bằng engine SQL, nhanh hơn với dữ liệu lớn.
- **Query folding**: đẩy bước biến đổi về nguồn; xem [Power Query M essentials](/library/dp600/power-query-m-essentials).
- **Fast Copy** và **incremental refresh** giúp giảm thời gian nạp.
- Hỗ trợ Git và deployment pipelines (Dataflow Gen2 CI/CD).

## Pipeline

Pipeline là bản vẽ điều phối:

```text
Lookup (đọc bảng cấu hình)
  -> ForEach (lặp theo @activity('Lookup').output.value)
       -> Copy activity (nguồn: @item().SourceTable, đích: lakehouse)
  -> Notebook activity (biến đổi, nhận tham số load_date)
  -> If Condition (kiểm tra số dòng) -> gửi thông báo khi lỗi
```

Trigger: schedule, event-based (ví dụ file mới), chạy thủ công hoặc gọi API. Tham số dùng cú pháp `@pipeline().parameters.LoadDate`.

## Notebook

```python
from pyspark.sql import functions as F

raw = spark.read.option("header", True).csv("Files/raw/orders/")
clean = (raw.dropDuplicates(["OrderId"])
            .withColumn("Amount", F.col("Amount").cast("decimal(18,2)"))
            .filter(F.col("Amount").isNotNull()))
clean.write.mode("overwrite").format("delta").saveAsTable("silver.orders")
```

Xem thêm [PySpark essentials](/library/dp600/pyspark-essentials). Notebook nhận tham số từ pipeline qua parameter cell.

## Mirroring và shortcuts

| Cơ chế | Dùng khi |
| --- | --- |
| Mirroring | Cần bản sao gần thời gian thực của Azure SQL, Cosmos DB, Snowflake... vào OneLake dạng Delta, ít vận hành. Compute replicate không tính vào CU, lưu trữ miễn phí tới hạn mức theo SKU; truy vấn vẫn tốn CU. |
| Shortcut | Không muốn copy, chỉ tham chiếu dữ liệu (S3, ADLS, OneLake item khác). Xem [OneLake và shortcuts](/library/dp600/onelake-shortcuts). |
| Copy activity / job | Cần kiểm soát lịch, sao chép từ nhiều loại nguồn, có biến đổi nhẹ. |

## Real-Time

Dữ liệu sự kiện đi qua **Eventstream** vào Eventhouse hoặc lakehouse; **Real-Time hub** là nơi khám phá các luồng. Xem [KQL và Real-Time Intelligence](/library/dp600/kql-real-time-intelligence).

## Sai lầm thường gặp

1. Dùng Dataflow Gen2 cho khối lượng khổng lồ mà không bật staging/folding.
2. Dùng pipeline để biến đổi phức tạp thay vì gọi notebook/dataflow.
3. Chọn mirroring cho nguồn không phải cơ sở dữ liệu được hỗ trợ.
4. Nguồn on-premises mà quên gateway trong connection.
5. Đưa secret vào mã thay vì connection hoặc Key Vault.

## Mẹo làm bài

Nhìn đối tượng người dùng trước: "analyst không code" thường là Dataflow Gen2; "data engineer, dữ liệu lớn" là notebook hoặc Copy; "gần thời gian thực từ database vận hành" là mirroring; "điều phối nhiều bước" là pipeline.
