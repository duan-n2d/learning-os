---
title: Lakehouse, Warehouse hay Eventhouse
summary: Hướng dẫn chọn data store trong Fabric theo loại dữ liệu, kỹ năng nhóm, transaction và độ trễ.
category: Prepare data
level: intermediate
minutes: 9
order: 2
tags: [lakehouse, warehouse, eventhouse, decision]
---

# Lakehouse, Warehouse hay Eventhouse

Câu hỏi "chọn data store nào" xuất hiện rất thường xuyên trong phần Prepare data. Ba lựa chọn chính đều lưu dạng Delta (hoặc có thể expose Delta) trong OneLake, nhưng khác nhau ở cách ghi, ngôn ngữ và loại workload.

## Bảng so sánh

| Tiêu chí | Lakehouse | Warehouse | Eventhouse (KQL database) |
| --- | --- | --- | --- |
| Dữ liệu | Có cấu trúc, bán cấu trúc, phi cấu trúc | Có cấu trúc | Streaming, log, time-series |
| Ngôn ngữ ghi | Spark (PySpark, SQL, Scala, R), pipeline, dataflow | T-SQL (DML, DDL đầy đủ) | KQL, ingestion từ eventstream |
| Ngôn ngữ đọc | Spark, T-SQL (chỉ đọc qua SQL analytics endpoint) | T-SQL | KQL (và một phần T-SQL) |
| Transaction | ACID trên từng bảng | ACID nhiều bảng (snapshot isolation) | Không phải OLTP |
| Chuyên gia phù hợp | Data engineer, data scientist | SQL developer, BI developer | Real-time/IoT analyst |
| Độ trễ | Batch hoặc micro-batch | Batch | Gần thời gian thực |

## Khi nào chọn gì

**Lakehouse** khi:
- Cần Spark, ML, xử lý file lớn hoặc dữ liệu chưa có cấu trúc.
- Kiến trúc medallion (bronze, silver, gold) và nhóm có kỹ năng Python.

**Warehouse** khi:
- Nhóm quen T-SQL, cần INSERT/UPDATE/DELETE/MERGE, stored procedure ETL.
- Cần transaction nhiều bảng.

**Eventhouse** khi:
- Telemetry, log, dữ liệu cảm biến cần truy vấn ad hoc thời gian thực.
- Cần KQL và các hàm time-series.

Có thể kết hợp: lakehouse làm bronze/silver bằng Spark, warehouse làm gold bằng T-SQL, rồi cùng truy vấn chéo (cross-database) hoặc dùng chung bằng shortcut.

```sql
-- Join giữa lakehouse và warehouse trong cùng workspace bằng tên 3 phần
SELECT c.Country, SUM(o.Amount) AS Revenue
FROM LH_Silver.dbo.orders AS o
JOIN WH_Gold.dbo.dim_customer AS c ON o.CustomerId = c.CustomerId
GROUP BY c.Country;
```

## SQL analytics endpoint: hiểu đúng

Mỗi lakehouse tự có SQL analytics endpoint:

- **Chỉ đọc** dữ liệu bảng Delta. Không INSERT/UPDATE/DELETE, không tạo bảng.
- Cho phép tạo view, function, stored procedure, gán security (RLS, CLS, dynamic data masking).
- Đồng bộ metadata có độ trễ ngắn sau khi Spark ghi bảng.

Warehouse mới là nơi ghi bằng T-SQL. Xem chi tiết ở [T-SQL trong Warehouse](/library/dp600/tsql-warehouse).

## Eventhouse và OneLake

Dữ liệu KQL không tự hiện dạng Delta; bật **OneLake availability** để Spark, SQL endpoint và Direct Lake dùng được. Chi tiết ở [KQL và Real-Time Intelligence](/library/dp600/kql-real-time-intelligence).

## Kịch bản mẫu

1. *Nhóm có data engineer dùng Spark và analyst dùng SQL, dữ liệu thô là file JSON lớn.* Lakehouse: Spark ghi bảng Delta, analyst đọc bằng SQL analytics endpoint.
2. *Hệ thống kế toán cần cập nhật số dư trong một giao dịch gồm hai bảng.* Warehouse.
3. *Cảm biến gửi hàng triệu sự kiện mỗi phút, cần cảnh báo trong vài giây.* Eventstream vào Eventhouse, Activator cho cảnh báo.
4. *Cần chia sẻ bảng khách hàng của team khác mà không copy.* Shortcut vào lakehouse. Xem [OneLake và shortcuts](/library/dp600/onelake-shortcuts).

## Sai lầm thường gặp

- Chọn lakehouse rồi mong INSERT bằng T-SQL trên endpoint.
- Chọn Warehouse cho dữ liệu phi cấu trúc (ảnh, JSON lồng sâu).
- Nghĩ Eventhouse thay thế lakehouse cho batch lớn.
- Quên rằng Warehouse không hỗ trợ trigger, materialized view và enforce khóa chính.

## Mẹo làm bài

Tìm từ khóa quyết định: "multi-table transaction" hoặc "T-SQL DML" là Warehouse; "Spark", "unstructured", "ML" là Lakehouse; "telemetry", "real-time", "KQL" là Eventhouse. Nếu đề nói "không muốn copy dữ liệu", nghĩ tới shortcut hoặc mirroring.
