---
title: Thiết kế star schema cho lakehouse, warehouse và semantic model
summary: Fact, dimension, grain, surrogate key, SCD, denormalize, role-playing và bridge table, từ lớp lưu trữ đến semantic model.
category: Prepare data
level: intermediate
minutes: 9
order: 8
concepts: [data/star-schema, data/semantic-layer]
tags: [star schema, dimensional modeling, scd, fact, dimension]
---

# Thiết kế star schema

Star schema là mô hình chuẩn cho phân tích: một hoặc vài **fact table** ở giữa, các **dimension table** xung quanh. Đề thi xem nó là kỹ năng nền cho cả lớp lưu trữ (lakehouse/warehouse) lẫn semantic model, và liên quan trực tiếp đến hiệu năng DAX.

## Thành phần

| Thành phần | Nội dung | Ví dụ |
| --- | --- | --- |
| Fact | Số đo (measure) và khóa ngoại tới dimension, ở một grain xác định | `fact_sales`: OrderLineId, DateKey, ProductKey, Qty, Amount |
| Dimension | Thuộc tính mô tả dùng để lọc/nhóm | `dim_product`, `dim_customer`, `dim_date` |
| Grain | Một dòng fact đại diện cho cái gì | Một dòng hóa đơn |
| Surrogate key | Khóa số nguyên do hệ thống phân phối, tách khỏi khóa nghiệp vụ | `CustomerKey` |

Quy trình thiết kế: chọn quy trình nghiệp vụ, **khai báo grain**, xác định dimension, rồi xác định measure. Mọi dimension gắn vào fact phải đúng grain.

## Denormalize: từ snowflake sang star

Nguồn OLTP thường chuẩn hóa: product, subcategory, category là ba bảng. Với phân tích, gộp thành một `dim_product` phẳng.

```sql
CREATE TABLE gold.dim_product AS
SELECT p.ProductId        AS ProductKey,
       p.Name             AS ProductName,
       s.Name             AS Subcategory,
       c.Name             AS Category
FROM silver.product p
JOIN silver.subcategory s ON p.SubcategoryId = s.SubcategoryId
JOIN silver.category c    ON s.CategoryId = c.CategoryId;
```

Lợi ích: ít join, lọc đơn giản, model nhỏ và nhanh hơn trong VertiPaq.

## Slowly changing dimension

| Kiểu | Hành vi | Dùng khi |
| --- | --- | --- |
| SCD 1 | Ghi đè giá trị | Sửa lỗi, không cần lịch sử |
| SCD 2 | Thêm dòng mới (ngày hiệu lực, cờ hiện hành) | Cần phân tích theo giá trị tại thời điểm giao dịch |

Với SCD 2, fact trỏ tới surrogate key đúng phiên bản; trong Delta thường triển khai bằng MERGE (xem [PySpark essentials](/library/dp600/pyspark-essentials)) hoặc `MERGE` trong Warehouse ([T-SQL trong Warehouse](/library/dp600/tsql-warehouse)).

## Late-arriving dimension và Unknown member

Khi fact tới trước dimension, gán khóa của dòng **Unknown** (khóa mặc định) để không mất dòng trong báo cáo, sau đó cập nhật khi dimension tới. Nhớ rằng trong Warehouse foreign key chỉ NOT ENFORCED nên engine sẽ không bắt lỗi giúp bạn.

## Date dimension

Tạo `dim_date` liên tục, mỗi ngày một dòng, có Year, Quarter, Month, MonthNumber (để sort) và các cờ như IsWorkday. Trong semantic model: đánh dấu **Mark as date table** và tắt auto date/time. Xem [DAX time intelligence](/library/dp600/dax-time-intelligence).

## Trong semantic model

- Quan hệ **one-to-many** từ dimension sang fact, hướng lọc Single.
- **Role-playing dimension**: một `dim_date` cho OrderDate và ShipDate; một quan hệ active, quan hệ còn lại inactive và dùng `USERELATIONSHIP`.
- **Bridge table** giải quyết many-to-many (khách hàng và tài khoản) bằng hai quan hệ one-to-many.
- **Conformed dimension**: dimension dùng chung cho nhiều fact (Sales, Budget).
- Ẩn cột khóa, đặt Sort by column, dùng display folder.

```dax
Shipped Sales =
CALCULATE ( [Sales], USERELATIONSHIP ( 'Sales'[ShipDate], 'Date'[Date] ) )
```

Xem thêm [Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake).

## Lakehouse hay warehouse cho star schema

Cả hai đều dùng được. Lakehouse: Spark xây gold dimension/fact dạng Delta. Warehouse: T-SQL (CTAS, MERGE) và stored procedure. Chọn theo kỹ năng nhóm; xem [Lakehouse vs Warehouse vs Eventhouse](/library/dp600/lakehouse-warehouse-eventhouse).

## Sai lầm thường gặp

1. Trộn nhiều grain trong một fact.
2. Dùng cross-filter Both khắp nơi thay vì sửa mô hình.
3. Để dim_date thiếu ngày, làm time intelligence sai.
4. Giữ snowflake nhiều cấp trong semantic model.
5. Dùng khóa nghiệp vụ thay surrogate key khi dimension có SCD 2.

## Mẹo làm bài

Từ khóa "giữ lịch sử thay đổi" là SCD 2; "lọc/nhóm" là dimension; "số đo, có khóa ngoại" là fact; "một dimension dùng nhiều ngày khác nhau" là role-playing.
