---
title: PySpark thiết yếu trong Fabric
summary: Đọc, biến đổi, join, upsert Delta bằng PySpark trong notebook Fabric, cùng tham số, notebookutils và lỗi hay gặp.
category: Prepare data
level: intermediate
minutes: 9
order: 6
tags: [pyspark, notebook, delta, spark]
---

# PySpark thiết yếu trong Fabric

Notebook là công cụ chính cho data engineer trong Fabric khi dữ liệu lớn hoặc logic phức tạp. Đề DP-600 không yêu cầu bạn viết chương trình dài, nhưng cần đọc hiểu đoạn PySpark ngắn và biết mẫu chuẩn: đọc, làm sạch, join, aggregate, ghi Delta, upsert.

## Môi trường

- Ngôn ngữ: PySpark, Spark SQL, Scala, SparkR; đổi theo cell bằng `%%sql`, `%%pyspark`. Có thêm Python notebook (không Spark) cho dữ liệu nhỏ.
- **Starter pool**: session khởi động nhanh. **Custom pool**: chọn node size/autoscale, khởi động chậm hơn.
- **High concurrency mode**: nhiều notebook chia sẻ một session.
- **Environment**: gói thư viện và cấu hình Spark tái sử dụng.
- Gắn **default lakehouse** để dùng tên bảng ngắn.

## Đọc và ghi

```python
from pyspark.sql import functions as F

# CSV với header, schema tự suy ra
raw = (spark.read.option("header", True).option("inferSchema", True)
       .csv("Files/raw/orders/"))

# Bảng Delta trong lakehouse
cust = spark.read.table("silver.customer")

clean = (raw.dropDuplicates(["OrderId"])
            .withColumn("OrderDate", F.to_date("OrderDate"))
            .filter(F.col("Amount").isNotNull() & (F.col("Amount") > 0)))

(clean.write.mode("overwrite").format("delta").saveAsTable("silver.orders"))
```

Với dữ liệu lớn nên khai báo schema tường minh thay vì `inferSchema`.

## Join và aggregate

```python
fact = (clean.join(cust, "CustomerId", "left")
             .groupBy("Country", F.year("OrderDate").alias("Year"))
             .agg(F.sum("Amount").alias("Revenue"),
                  F.countDistinct("OrderId").alias("Orders")))
fact.write.mode("overwrite").saveAsTable("gold.sales_by_country_year")
```

Join bảng nhỏ nên dùng `F.broadcast(dim)` để tránh shuffle lớn.

## Upsert (MERGE) vào Delta

```python
from delta.tables import DeltaTable

tgt = DeltaTable.forName(spark, "silver.customer")
(tgt.alias("t")
    .merge(updates.alias("s"), "t.CustomerId = s.CustomerId")
    .whenMatchedUpdateAll()
    .whenNotMatchedInsertAll()
    .execute())
```

Append sẽ tạo bản ghi trùng; overwrite làm mất dữ liệu cũ; merge mới là upsert đúng nghĩa.

## Schema evolution

```python
(df.write.format("delta").mode("append")
   .option("mergeSchema", "true").saveAsTable("silver.orders"))
```

`mergeSchema` thêm cột mới khi append; `overwriteSchema` dùng cùng overwrite khi đổi hẳn schema.

## Bảo trì bảng

```python
spark.sql("OPTIMIZE silver.orders VORDER")
spark.sql("VACUUM silver.orders RETAIN 168 HOURS")
```

OPTIMIZE gộp file nhỏ; VACUUM xóa file cũ quá retention (mặc định 7 ngày). Chi tiết ở [Performance tuning](/library/dp600/performance-tuning).

## Tham số và điều phối

- Đánh dấu cell là **parameter cell** để Notebook activity của pipeline ghi đè giá trị (ví dụ `load_date`).
- `notebookutils.notebook.run` chạy notebook khác; `runMultiple` chạy song song:

  ```python
  notebookutils.notebook.run(
      "Clean_Silver", 600, {"load_date": "2026-11-29"}
  )
  ```
- `notebookutils.credentials` lấy token/secret (Key Vault); `notebookutils.fs` thao tác file.

Xem cách đặt notebook vào pipeline ở [Dataflows vs pipelines vs notebooks](/library/dp600/dataflows-pipelines-notebooks).

## Kiểm tra chất lượng

```python
nulls = clean.select([F.count(F.when(F.col(c).isNull(), c)).alias(c) for c in clean.columns])
nulls.show()
```

Tránh `toPandas()` trên dữ liệu lớn: nó kéo mọi thứ về driver. Aggregate hoặc lọc trong Spark trước.

## Sai lầm thường gặp

1. Đọc CSV mà quên `header`, mọi cột thành string.
2. Dùng pandas cho bảng hàng trăm triệu dòng.
3. Overwrite thay vì merge khi cần giữ dữ liệu cũ.
4. Tạo quá nhiều file nhỏ (nên bật optimize write hoặc OPTIMIZE).
5. Ghi cột kiểu complex (struct/array) vào bảng định dùng cho Direct Lake.

## Mẹo làm bài

Khi thấy `DeltaTable.merge`, nghĩ ngay "upsert". Khi thấy `mergeSchema`, nghĩ "schema evolution khi append". Khi thấy `VORDER`, nghĩ "tối ưu đọc cho Direct Lake/SQL".
