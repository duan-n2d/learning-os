---
title: PySpark DataFrame essentials
summary: Đọc, biến đổi, gộp, window và ghi DataFrame bằng PySpark; lazy evaluation, shuffle và những lỗi hiệu năng phổ biến.
category: Data Transformation and Modeling
level: intermediate
minutes: 9
order: 3
tags: [pyspark, dataframe, window, udf]
---

# PySpark DataFrame essentials

## Mô hình thực thi

DataFrame là bảng phân tán có schema. Các phép biến đổi (`select`, `filter`, `join`, `groupBy`) là **lazy**: chúng chỉ xây kế hoạch. Chỉ khi gặp **action** (`count`, `show`, `collect`, `write`) Spark mới chạy, và optimizer Catalyst tối ưu cả kế hoạch. Phép **narrow** (filter, select) không cần chuyển dữ liệu giữa node; phép **wide** (groupBy, join, distinct, orderBy) cần shuffle nên tốn kém.

## Đọc dữ liệu

```python
from pyspark.sql import functions as F
from pyspark.sql import Window

orders = spark.read.table("main.silver.orders")
raw = (spark.read.format("json")
         .load("/Volumes/main/raw/landing/orders/"))
```

Trong notebook Databricks, `spark` đã có sẵn. Dùng `display(df)` để xem bảng tương tác; `df.printSchema()` xem schema.

## Chọn, lọc, thêm cột

```python
clean = (orders
    .filter(F.col("amount") > 0)
    .withColumn("total", F.col("qty") * F.col("price"))
    .withColumn("tier", F.when(F.col("amount") >= 1000, "high").otherwise("low"))
    .select("order_id", "customer_id", "total", "tier"))
```

`withColumn` thêm hoặc thay một cột; `selectExpr` nhận biểu thức SQL; `drop`, `withColumnRenamed` xử lý tên cột.

## Gộp nhóm

```python
daily = (orders.groupBy("order_date")
    .agg(F.sum("amount").alias("revenue"),
         F.countDistinct("customer_id").alias("customers")))
```

## Join

```python
joined = orders.join(customers, orders.customer_id == customers.id, "left")
anti   = orders.join(customers, orders.customer_id == customers.id, "left_anti")

from pyspark.sql.functions import broadcast
fast = orders.join(broadcast(small_dim), "dim_key")
```

Các kiểu join: `inner`, `left`, `right`, `full`, `left_semi`, `left_anti`, `cross`. Broadcast bảng nhỏ giúp tránh shuffle bảng lớn.

## Window

```python
w = Window.partitionBy("customer_id").orderBy(F.col("order_date").desc())
latest = (orders
    .withColumn("rn", F.row_number().over(w))
    .filter("rn = 1")
    .drop("rn"))
```

Dùng pattern này để giữ bản ghi mới nhất mỗi khoá. `dropDuplicates(["id"])` chỉ giữ một dòng bất kỳ trong nhóm trùng, không đảm bảo dòng mới nhất.

## Kiểu phức tạp và JSON

```python
parsed = raw.withColumn("p", F.from_json("payload", "id INT, tags ARRAY<STRING>"))
flat = (parsed.select("p.id", F.explode("p.tags").alias("tag")))

# Higher-order function qua biểu thức
df.withColumn("gross", F.expr("transform(prices, p -> p * 1.1)"))
```

## Xử lý null

```python
df.na.fill({"country": "unknown"})
df.withColumn("c", F.coalesce("a", "b", F.lit(0)))
df.filter(F.col("x").isNotNull())
```

## Ghi dữ liệu

```python
(clean.write
   .format("delta")
   .mode("overwrite")          # append | overwrite | ignore | error
   .saveAsTable("main.gold.orders_clean"))

# thêm cột mới khi append
clean.write.mode("append").option("mergeSchema", "true").saveAsTable("main.gold.orders_clean")
```

Chế độ ghi mặc định là `error` (lỗi nếu đích tồn tại). Với Unity Catalog nên dùng `saveAsTable` và tên ba cấp.

## UDF

Hàm built-in (có Catalyst/Photon tối ưu) luôn nhanh hơn Python UDF. Nếu bắt buộc dùng UDF, ưu tiên Pandas UDF (vectorized) hoặc SQL UDF đăng ký trong Unity Catalog.

```python
from pyspark.sql.functions import udf
@udf("string")
def initials(name):
    return "".join(p[0] for p in name.split())
```

## Hiệu năng cơ bản

- Tránh `collect()` trên dữ liệu lớn: kết quả dồn về driver và có thể gây out-of-memory.
- Lọc và chọn cột sớm; Delta dùng statistics để bỏ qua file.
- `spark.sql.shuffle.partitions` (mặc định 200) quyết định số partition sau shuffle; Adaptive Query Execution (AQE) tự gộp partition nhỏ và xử lý skew.
- Dùng `cache()` chỉ khi một DataFrame được dùng lại nhiều lần.

## Lỗi hay gặp

- So sánh với null bằng `==` thay vì `isNull()`.
- Quên rằng `df.write.mode("overwrite")` thay toàn bộ dữ liệu bảng.
- Gọi `count()` liên tục trong vòng lặp làm kế hoạch chạy lại nhiều lần.

Phiên bản SQL của các mẫu này nằm ở [Spark SQL cheat sheet](/library/databricks-de/spark-sql-cheat-sheet).

## When not to use this approach

Do not reach for a Python UDF or pandas UDF for an operation already expressed by a built-in Spark function. Use a UDF only when required semantics cannot be expressed natively, then measure serialization, null behavior, and execution-plan impact.

## Worked example

For decimal prices, use explicit decimal arithmetic and a native conditional expression to apply tax. Compare schema, null handling, and a small expected-output fixture before considering a UDF; Python overhead is not justified for a simple expression.
