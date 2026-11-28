---
title: OneLake và shortcuts
summary: OneLake là gì, cấu trúc đường dẫn, shortcut nội bộ và ngoài, quyền truy cập và các hạn chế cần nhớ.
category: Prepare data
level: beginner
minutes: 8
order: 1
tags: [onelake, shortcut, delta]
---

# OneLake và shortcuts

OneLake là data lake logic duy nhất của tenant Fabric, xây trên ADLS Gen2. Bạn không "tạo" OneLake: nó tồn tại sẵn, và mỗi workspace/item là một thư mục trong đó. Mọi engine (Spark, SQL, KQL, Analysis Services) đều đọc cùng một bản dữ liệu Delta, nên không cần copy giữa các workload.

## Cấu trúc và đường dẫn

Đường dẫn ABFS có dạng:

```text
abfss://<workspace>@onelake.dfs.fabric.microsoft.com/<item>.<itemtype>/Tables/<table>
abfss://Sales@onelake.dfs.fabric.microsoft.com/Gold.Lakehouse/Files/raw/orders.csv
```

Có thể dùng tên hoặc GUID của workspace và item. Trong lakehouse có hai vùng:

| Vùng | Nội dung | Dùng khi |
| --- | --- | --- |
| Tables | Bảng Delta quản lý | Dữ liệu có schema, truy vấn SQL, semantic model |
| Files | File tự do (CSV, JSON, Parquet, ảnh) | Landing zone, dữ liệu thô |

## Shortcut là gì

Shortcut là đối tượng trỏ tới dữ liệu ở nơi khác và hiện như một thư mục bình thường. **Không copy dữ liệu**, nên dữ liệu luôn mới và không tốn thêm lưu trữ.

Đích của shortcut:

- Item khác trong OneLake (lakehouse, warehouse, KQL database, ở workspace khác cũng được).
- ADLS Gen2, Amazon S3, Google Cloud Storage, Dataverse và một số nguồn khác.

```python
# Sau khi tạo shortcut "dim_customer" trong Tables, đọc như bảng cục bộ
df = spark.read.table("dim_customer")
df.groupBy("country").count().show()
```

## Quy tắc hay bị hỏi

1. **Tables chỉ nhận thư mục Delta**: shortcut dưới Tables phải trỏ tới thư mục chứa `_delta_log`. Muốn dùng Parquet/CSV thuần thì đặt ở Files rồi chuyển thành Delta.
2. **Xóa shortcut không xóa dữ liệu gốc.** Nhưng ghi hoặc xóa file bên trong đường dẫn shortcut nội bộ OneLake có thể tác động dữ liệu đích, nên cần quản lý quyền ghi.
3. **Quyền truy cập**:
   - Shortcut nội bộ OneLake: kiểm tra theo danh tính người gọi trên dữ liệu đích (passthrough). Người dùng cần quyền ở đích.
   - Shortcut ngoài (S3, ADLS): dùng credential của connection được cấu hình khi tạo shortcut.
4. SQL analytics endpoint và Direct Lake đọc được bảng qua shortcut nếu là Delta hợp lệ.
5. Direct Lake có giới hạn region: workspace chứa model và nguồn phải cùng region; workaround là tạo lakehouse trong workspace đích rồi shortcut tới bảng.

## Shortcut khác Copy và mirroring

| Cách | Copy dữ liệu | Độ trễ | Phù hợp |
| --- | --- | --- | --- |
| Shortcut | Không | Luôn hiện trạng nguồn | Dùng chung dữ liệu, tránh nhân bản |
| Copy activity / dataflow | Có | Theo lịch | Cần biến đổi, kiểm soát hiệu năng |
| Mirroring | Có (replicate liên tục) | Gần thời gian thực | Cơ sở dữ liệu vận hành (Azure SQL, Cosmos DB, Snowflake...) |

Mirroring không dành cho bucket S3: với S3 thì dùng shortcut. Xem so sánh công cụ ở [Dataflows vs pipelines vs notebooks](/library/dp600/dataflows-pipelines-notebooks).

## Bảo vệ dữ liệu trên OneLake

- Workspace roles quyết định ai đọc được file qua OneLake (xem [Workspace roles](/library/dp600/workspace-roles-item-permissions)).
- **OneLake security (data access roles)** giới hạn đọc theo thư mục/bảng.
- OneLake có soft delete: file bị xóa giữ được một thời gian để khôi phục.

## Khám phá dữ liệu

**OneLake catalog** là nơi tìm item trong tenant theo từ khóa, loại và endorsement, và là câu trả lời thường gặp cho "discover data". **Real-Time hub** là nơi khám phá luồng streaming. Với dữ liệu KQL, bật **OneLake availability** để có bản Delta trong OneLake (xem [KQL và Real-Time Intelligence](/library/dp600/kql-real-time-intelligence)). Semantic model Import cũng có thể bật **OneLake integration** để ghi bảng thành Delta.

## Sai lầm thường gặp

- Tạo shortcut tới thư mục Parquet không có log rồi mong nó thành bảng.
- Cho rằng quyền ở nơi tạo shortcut đủ để đọc dữ liệu đích.
- Dùng shortcut khi cần cô lập hiệu năng khỏi nguồn (nguồn chậm thì truy vấn cũng chậm).
