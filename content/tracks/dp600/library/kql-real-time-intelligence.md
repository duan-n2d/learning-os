---
title: KQL và Real-Time Intelligence
summary: Eventhouse, eventstream, Real-Time hub, Activator và các toán tử KQL thường gặp trong đề thi.
category: Prepare data
level: intermediate
minutes: 8
order: 7
tags: [kql, eventhouse, eventstream, real-time]
---

# KQL và Real-Time Intelligence

Real-Time Intelligence (RTI) là workload của Fabric cho dữ liệu sự kiện: telemetry, log, clickstream. Đề DP-600 yêu cầu bạn nhận ra khi nào dùng nó, và đọc viết KQL cơ bản (select, filter, aggregate).

## Các thành phần

| Thành phần | Vai trò |
| --- | --- |
| Real-Time hub | Nơi trung tâm khám phá và kết nối luồng dữ liệu của tenant |
| Eventstream | Nạp, biến đổi nhẹ, định tuyến sự kiện tới nhiều đích |
| Eventhouse | Chứa một hoặc nhiều KQL database, tối ưu cho time-series |
| KQL queryset | Lưu truy vấn KQL (hoặc SQL) để chia sẻ |
| Real-Time dashboard | Dashboard tự cập nhật từ truy vấn KQL |
| Activator | Phát hiện điều kiện và kích hoạt hành động (email, Teams, chạy item) |

Chọn Eventhouse khi dữ liệu là streaming/log khối lượng lớn cần truy vấn thời gian thực. Chọn lakehouse khi xử lý batch bằng Spark. Xem [Lakehouse vs Warehouse vs Eventhouse](/library/dp600/lakehouse-warehouse-eventhouse).

## OneLake availability và tích hợp

Dữ liệu KQL không tự có bản Delta. Bật **OneLake availability** trên KQL database hoặc bảng để dữ liệu hiện ở OneLake dạng Delta, khi đó Spark, SQL analytics endpoint và Direct Lake dùng được (không copy thủ công). Semantic model cũng có thể DirectQuery thẳng tới KQL database. Xem [OneLake và shortcuts](/library/dp600/onelake-shortcuts).

## KQL đọc từ trái sang phải

KQL là pipeline: bảng, rồi các toán tử nối bằng `|`.

```kusto
Events
| where Timestamp > ago(1h) and Level == "Error"
| summarize ErrorCount = count() by Source, bin(Timestamp, 5m)
| order by ErrorCount desc
| take 10
```

Các toán tử chính:

| Toán tử | Tác dụng | SQL tương đương |
| --- | --- | --- |
| `where` | Lọc dòng | WHERE |
| `project` | Chọn/đổi tên cột | SELECT |
| `extend` | Thêm cột tính toán | SELECT *, expr |
| `summarize ... by` | Tổng hợp theo nhóm | GROUP BY |
| `top N by` | N dòng lớn nhất | ORDER BY ... TOP |
| `take N` | N dòng bất kỳ | TOP N (không thứ tự) |
| `join kind=` | Nối bảng | JOIN |
| `render` | Vẽ biểu đồ | (không có) |

Ví dụ lấy bản ghi mới nhất của mỗi thiết bị và vẽ biểu đồ thời gian:

```kusto
Devices
| summarize arg_max(Timestamp, *) by DeviceId

Telemetry
| where Timestamp > ago(1d)
| summarize avg(Temp) by bin(Timestamp, 15m)
| render timechart
```

Lưu ý: `has` tìm theo token và nhanh hơn `contains` (tìm chuỗi con). Tên bảng, cột và hàm phân biệt hoa thường. `let` khai báo biến hoặc bảng tạm.

## Chính sách trong KQL database

- **Update policy**: khi dữ liệu vào bảng nguồn, tự chạy một query và ghi vào bảng đích, dùng để biến đổi lúc ingest.
- **Materialized view**: tổng hợp duy trì tự động (ví dụ `arg_max`, `sum` theo nhóm).
- **Retention** và **caching policy**: thời gian giữ dữ liệu và phần dữ liệu nóng.

## Truy vấn dữ liệu bằng ba ngôn ngữ

Cùng một câu hỏi "tổng doanh thu theo category":

```sql
SELECT Category, SUM(Amount) FROM Sales GROUP BY Category;   -- T-SQL
```
```kusto
Sales | summarize sum(Amount) by Category                     // KQL
```
```dax
EVALUATE SUMMARIZECOLUMNS('Product'[Category], "Rev", SUM(Sales[Amount]))  -- DAX
```

Đề hay đưa một đoạn và hỏi nó thuộc ngôn ngữ nào hoặc sửa lỗi cú pháp. Dấu hiệu: `|` là KQL, `EVALUATE` là DAX, `SELECT ... FROM` là T-SQL.

## Real-Time hub và Activator

Real-Time hub liệt kê data streams, nguồn Microsoft (Event Hubs, IoT Hub...), Fabric events và Azure events để bạn kết nối vào eventstream. Activator theo dõi dữ liệu và kích hoạt hành động khi điều kiện đúng (ví dụ nhiệt độ vượt ngưỡng). Pipeline cũng có thể chạy theo sự kiện qua event-based trigger.

## Sai lầm thường gặp

1. Dùng `take` khi cần dòng lớn nhất (cần `top ... by`).
2. Quên `bin()` khi nhóm theo thời gian, ra mỗi mili giây một nhóm.
3. Đặt bảng lớn bên phải của `join`.
4. Nghĩ KQL database tự là bảng Delta trong OneLake mà không bật availability.

## Mẹo làm bài

"Telemetry thời gian thực, truy vấn ad hoc" là Eventhouse. "Định tuyến sự kiện tới nhiều đích" là Eventstream. "Cảnh báo khi điều kiện xảy ra" là Activator. Trong câu KQL, tìm `summarize` và `bin` khi đề hỏi tổng hợp theo cửa sổ thời gian.
