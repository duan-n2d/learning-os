---
title: Spark SQL cheat sheet
summary: Các mẫu SQL hay gặp trong đề thi - join, window, dedupe, kiểu phức tạp, higher-order function, PIVOT, MERGE.
category: Data Transformation and Modeling
level: intermediate
minutes: 9
order: 2
tags: [spark sql, window, join, higher-order function]
---

# Spark SQL cheat sheet

Bảng tóm tắt các mẫu bạn nên gõ được không cần tra cứu.

## Các loại join

```sql
-- INNER: chỉ dòng khớp cả hai phía
SELECT o.id, c.name FROM orders o JOIN customers c ON o.cid = c.id;

-- LEFT OUTER: giữ mọi dòng bên trái
SELECT o.id, c.name FROM orders o LEFT JOIN customers c ON o.cid = c.id;

-- LEFT SEMI: dòng trái CÓ khớp (chỉ cột trái, không nhân dòng)
SELECT * FROM orders o LEFT SEMI JOIN customers c ON o.cid = c.id;

-- LEFT ANTI: dòng trái KHÔNG có khớp
SELECT * FROM orders o LEFT ANTI JOIN customers c ON o.cid = c.id;
```

Join bảng lớn với bảng nhỏ: Spark tự broadcast khi bảng đủ nhỏ; ép bằng hint `/*+ BROADCAST(c) */`.

## Window function

Cú pháp: `func() OVER (PARTITION BY ... ORDER BY ... [frame])`. Window giữ nguyên số dòng, khác `GROUP BY`.

```sql
SELECT customer_id, order_date, amount,
       ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC) AS rn,
       SUM(amount)  OVER (PARTITION BY customer_id ORDER BY order_date
                          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total,
       LAG(amount)  OVER (PARTITION BY customer_id ORDER BY order_date) AS prev_amount
FROM orders;
```

`row_number` cho 1,2,3; `rank` đồng hạng rồi nhảy (1,1,3); `dense_rank` không nhảy (1,1,2).

## Dedupe giữ bản ghi mới nhất

```sql
SELECT * FROM events
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY updated_at DESC) = 1;
```

`QUALIFY` lọc theo kết quả window mà không cần subquery. `SELECT DISTINCT` chỉ loại dòng trùng toàn bộ cột.

## Kiểu phức tạp: struct, array, map, JSON

```sql
SELECT addr.city,                 -- struct: dấu chấm
       items[0].sku,              -- array: chỉ số từ 0
       attrs['color']             -- map: khoá
FROM raw_orders;

-- Mỗi phần tử array thành một dòng
SELECT id, explode(items) AS item FROM raw_orders;

-- Parse JSON string
SELECT from_json(payload, 'id INT, name STRING, tags ARRAY<STRING>') AS p FROM bronze;
SELECT p.* FROM (SELECT from_json(payload, 'id INT, name STRING') AS p FROM bronze);
```

`explode_outer` giữ dòng khi mảng null hoặc rỗng. `schema_of_json('{...}')` suy schema từ mẫu.

## Higher-order functions

Áp lambda lên array mà không phải explode rồi gom lại:

```sql
SELECT
  transform(prices, p -> p * 1.1)           AS gross_prices,
  filter(tags, t -> t LIKE 'promo%')        AS promo_tags,
  exists(prices, p -> p > 100)              AS has_expensive,
  aggregate(prices, 0D, (acc, p) -> acc + p) AS total
FROM products;
```

## PIVOT và CASE

```sql
SELECT * FROM monthly_sales
PIVOT (SUM(revenue) FOR month IN ('Jan', 'Feb', 'Mar'));

SELECT order_id,
       CASE WHEN amount >= 1000 THEN 'high'
            WHEN amount >= 100  THEN 'mid'
            ELSE 'low' END AS tier
FROM orders;
```

## View và CTE

```sql
CREATE OR REPLACE TEMP VIEW recent AS
SELECT * FROM orders WHERE order_date >= current_date() - INTERVAL 7 DAYS;

WITH daily AS (
  SELECT order_date, SUM(amount) AS rev FROM orders GROUP BY order_date
)
SELECT * FROM daily WHERE rev > 10000;
```

Temp view chỉ tồn tại trong session; view thường lưu trong catalog; `global_temp` chia sẻ giữa các session của cùng application.

## Ghi dữ liệu

```sql
CREATE TABLE main.gold.daily_rev AS SELECT ... ;           -- CTAS
INSERT INTO main.gold.daily_rev SELECT ... ;               -- thêm dòng
INSERT OVERWRITE main.gold.daily_rev SELECT ... ;          -- thay dữ liệu, giữ schema
CREATE OR REPLACE TABLE main.gold.daily_rev AS SELECT ... ;-- thay cả định nghĩa
```

## MERGE rút gọn

```sql
MERGE INTO tgt t USING src s ON t.id = s.id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

## Null và so sánh

`NULL = NULL` cho `NULL`, không phải true. Dùng `IS NULL`, `<=>` (null-safe equal) và `coalesce(a, b)`.

## Lỗi hay gặp

- Quên `STREAM` khi đọc nguồn streaming trong pipeline SQL.
- Nhầm `LEFT SEMI` và `LEFT ANTI`.
- Dùng `GROUP BY` khi cần giữ chi tiết dòng (phải dùng window).
- Chỉ số array bắt đầu từ 0 trong `arr[0]`.

Luyện cùng phiên bản API trong [PySpark DataFrame essentials](/library/databricks-de/pyspark-dataframe-essentials).

## Worked example

Given orders with grain one row per order line, aggregate line revenue by order before joining to one row per order. Check output grain and row count after the join; joining raw order rows to multiple lines duplicates order-level values.

## When not to use this approach

Do not paste a syntax fragment into production without checking its engine/version, input grain, null semantics, and execution plan. A syntactically valid query can still multiply rows or return an unintended result.
