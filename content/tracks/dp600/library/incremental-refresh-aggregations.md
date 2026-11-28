---
title: Incremental refresh, hybrid table và aggregations
summary: Cấu hình incremental refresh với RangeStart/RangeEnd, vai trò của query folding, user-defined và automatic aggregations, large format.
category: Semantic models
level: advanced
minutes: 9
order: 5
tags: [incremental refresh, aggregations, partition, large model]
---

# Incremental refresh, hybrid table và aggregations

Hai kỹ thuật chính để giữ semantic model lớn vẫn nhanh và refresh trong thời gian chấp nhận được: **incremental refresh** (chỉ refresh phần dữ liệu mới) và **aggregations** (bảng tổng hợp nhỏ trả lời truy vấn cấp cao).

## Incremental refresh

Ý tưởng: chia bảng Import thành các **partition** theo thời gian. Mỗi lần refresh chỉ nạp lại partition gần đây; partition cũ giữ nguyên.

### Cấu hình

1. Tạo hai tham số Power Query kiểu **Date/Time** tên đúng `RangeStart` và `RangeEnd`.
2. Lọc cột ngày của bảng: `>= RangeStart` và `< RangeEnd` (một đầu mở để không trùng dòng giữa partition).
3. Cấu hình chính sách trên bảng: giữ dữ liệu bao lâu (archive), refresh bao lâu gần đây (incremental).
4. Publish; service tạo partition và quản lý chúng.

```m
let
    Source   = Sql.Database("srv", "sales"),
    Fact     = Source{[Schema = "dbo", Item = "FactSales"]}[Data],
    Filtered = Table.SelectRows(Fact, each [OrderDate] >= RangeStart and [OrderDate] < RangeEnd)
in
    Filtered
```

### Điều kiện và lưu ý

- Cột lọc là Date/Time (hoặc date key số nguyên chuyển đổi), bất biến theo dòng (ngày tạo, không phải ngày sửa nếu dòng có thể đổi ngày).
- **Query folding rất quan trọng**: nếu bộ lọc không fold, mỗi lần refresh vẫn kéo toàn bộ bảng về rồi lọc. Xem [Power Query M essentials](/library/dp600/power-query-m-essentials).
- Có thể bật **detect data changes** (cột "last update") để chỉ refresh partition thực sự đổi.
- **Real-time data / hybrid table**: partition mới nhất dùng DirectQuery, phần còn lại Import, để dữ liệu gần thời gian thực. Hybrid table chỉ hỗ trợ với Import (không với Direct Lake).
- Partition do incremental refresh tạo ra có thể quản lý bằng XMLA (cần endpoint read-write). Xem [XMLA endpoint và external tools](/library/dp600/xmla-external-tools).
- Direct Lake không có partition ở tầng model: partition ở mức bảng Delta.

## Large semantic model storage format

Bật ở Settings của semantic model (Fabric/Premium) cho model Import rất lớn: model không dừng ở kích thước mặc định, nạp theo nhu cầu và hỗ trợ partition tốt hơn. Dùng cùng incremental refresh khi dữ liệu hàng trăm triệu đến hàng tỷ dòng.

## Aggregations

| Loại | Mô tả | Khi dùng |
| --- | --- | --- |
| User-defined | Bảng tổng hợp (thường Import) ánh xạ cột sang bảng chi tiết DirectQuery qua "Manage aggregations" | Fact rất lớn ở DirectQuery, truy vấn cấp cao cần nhanh |
| Automatic | Hệ thống học truy vấn và tự tạo/làm mới bảng aggregation trên model DirectQuery (Premium/Fabric) | Không muốn cấu hình thủ công |

Cách hoạt động của user-defined aggregation: truy vấn khớp mức tổng hợp (ví dụ Sales theo Date x Category) được trả lời từ bảng agg trong bộ nhớ; truy vấn chi tiết hơn đi xuống bảng DirectQuery. Bảng chi tiết là DirectQuery, bảng agg thường là Import, dimension dùng chung đặt **Dual** để join hiệu quả với cả hai.

Direct Lake không hỗ trợ user-defined aggregations; hiệu năng đến từ Delta tối ưu và VertiPaq. Xem [Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake).

## Tổng hợp ở nguồn

Đôi khi tốt nhất là tổng hợp ngay ở lakehouse/warehouse (CTAS, Spark) rồi nạp bảng nhỏ vào model: giảm dung lượng, nhanh hơn, dễ kiểm soát. Calculated column lớn trong Import tốn RAM, nên tính ở nguồn.

## Giảm kích thước model Import

- Xóa cột không dùng, giảm cardinality (datetime thành date + time).
- Đổi sang kiểu dữ liệu nhỏ hơn.
- Tắt auto date/time.
- Tính trước ở nguồn thay vì calculated column.
- Công cụ: VertiPaq Analyzer trong DAX Studio. Xem [Performance tuning](/library/dp600/performance-tuning).

## Sai lầm thường gặp

1. Đặt tên tham số sai (phải đúng `RangeStart` và `RangeEnd`) hoặc kiểu không phải Date/Time.
2. Dùng cả hai đầu "bằng" khiến dòng nằm hai partition.
3. Bộ lọc không fold, mất lợi ích của incremental refresh.
4. Tưởng incremental refresh áp dụng cho Direct Lake.
5. Quên đặt dimension ở Dual trong mô hình aggregations.

## Mẹo làm bài

"Bảng fact lớn, refresh quá lâu, dữ liệu cũ ít đổi" là incremental refresh. "Truy vấn cấp cao trên DirectQuery cần nhanh" là aggregations. "Dữ liệu mới nhất gần real-time nhưng lịch sử giữ Import" là hybrid table. Khi đề nói "refresh vẫn kéo toàn bộ", nghĩ tới query folding.
