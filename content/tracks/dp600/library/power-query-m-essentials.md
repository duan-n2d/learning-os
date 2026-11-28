---
title: Power Query M thiết yếu cho DP-600
summary: Cấu trúc let/in, query folding, merge/append, xử lý null và trùng, đổi kiểu, unpivot trong Power Query và Dataflow Gen2.
category: Prepare data
level: intermediate
minutes: 9
order: 4
tags: [power query, m, dataflow, folding]
---

# Power Query M thiết yếu

Power Query (ngôn ngữ M) là công cụ biến đổi của Dataflow Gen2 và Power BI Desktop. DP-600 không yêu cầu bạn học thuộc mọi hàm, nhưng cần đọc hiểu đoạn M ngắn, biết thao tác nào làm gì và hiểu **query folding**.

## Cấu trúc của một query

```m
let
    Source   = Sql.Database("srv.database.windows.net", "sales"),
    Orders   = Source{[Schema = "dbo", Item = "Orders"]}[Data],
    Filtered = Table.SelectRows(Orders, each [Amount] > 0),
    Typed    = Table.TransformColumnTypes(Filtered, {{"OrderDate", type date}, {"Qty", Int64.Type}})
in
    Typed
```

Mỗi bước là một tên gán cho biểu thức; bước sau dùng kết quả bước trước. `in` trả về bước cuối. Hàm bảng bắt đầu bằng `Table.`, hàm danh sách `List.`, hàm văn bản `Text.`.

## Query folding

Folding là việc Power Query dịch các bước thành truy vấn gốc (ví dụ SQL) rồi gửi về nguồn xử lý, thay vì kéo toàn bộ dữ liệu về.

| Thường fold | Thường làm mất folding |
| --- | --- |
| Chọn cột, lọc dòng, sắp xếp | Thêm cột Index |
| Group By, join cùng nguồn | Hàm M tùy chỉnh không dịch được |
| Đổi kiểu, đổi tên cột | `Table.Buffer`, kết hợp nguồn khác loại |

Kiểm tra: chuột phải bước, **View Native Query**; nếu bị mờ thì bước đó không fold. Nguyên tắc: **đặt các bước fold được lên trước**, đẩy lọc và chọn cột lên sớm. Với câu SQL tự viết, `Value.NativeQuery(..., [EnableFolding = true])` cho phép các bước sau tiếp tục fold khi nguồn hỗ trợ.

Folding quan trọng với incremental refresh: nếu bộ lọc `RangeStart/RangeEnd` không fold, mỗi lần refresh vẫn kéo toàn bộ bảng. Xem [Incremental refresh và aggregations](/library/dp600/incremental-refresh-aggregations).

## Thao tác thường gặp

```m
// Merge (join): kiểu Left outer
Merged = Table.NestedJoin(Orders, {"CustomerId"}, Customers, {"CustomerId"}, "Cust", JoinKind.LeftOuter),
Expanded = Table.ExpandTableColumn(Merged, "Cust", {"Country"}),

// Append (UNION ALL)
All = Table.Combine({Sales2025, Sales2026}),

// Bỏ trùng theo khóa
Dedup = Table.Distinct(Src, {"CustomerId"}),

// Thay null
NoNulls = Table.ReplaceValue(Src, null, 0, Replacer.ReplaceValue, {"Discount"}),

// Unpivot các cột tháng thành dạng dài
Long = Table.UnpivotOtherColumns(Src, {"Product"}, "Month", "Sales"),

// Group By
Totals = Table.Group(Src, {"Region"}, {{"Total", each List.Sum([Amount]), type number}}),

// Cột có điều kiện
Tier = Table.AddColumn(Src, "Tier", each if [Amount] >= 1000 then "High" else "Low", type text)
```

Các join kind: Inner, Left outer, Right outer, Full outer, **Left anti**, **Right anti**. Left anti trả dòng bảng trái không có khớp ở bảng phải, ví dụ khách chưa có đơn.

## Xử lý chất lượng dữ liệu

- **Trùng**: `Table.Distinct`; nếu cần giữ bản ghi mới nhất, sắp xếp trước rồi Distinct (cẩn thận hành vi giữ dòng đầu tiên, thường kèm `Table.Buffer`, vốn chặn folding).
- **Null**: Replace Values, Fill Down/Up, hoặc loại dòng bằng Remove Empty.
- **Kiểu dữ liệu**: đổi sớm và đúng; sai kiểu gây lỗi ở bước sau và ảnh hưởng folding.
- **Chuỗi**: `Text.Trim`, `Text.Upper`, `Text.Proper` để chuẩn hóa.
- **Column profiling**: mặc định chỉ xét 1000 dòng đầu; bật xét toàn bộ dataset khi cần đánh giá chính xác.

## Trong Dataflow Gen2

- Chọn **destination** và update method (Append/Replace) cho từng query.
- Bật **staging** cho query lớn; thử **Fast Copy** khi biến đổi đơn giản.
- Dùng **parameters** để tham số hóa; pipeline có thể truyền giá trị.
- Xem so sánh công cụ ở [Dataflows vs pipelines vs notebooks](/library/dp600/dataflows-pipelines-notebooks).

## Sai lầm thường gặp

1. Thêm Index hay Table.Buffer sớm, làm mất folding cho các bước sau.
2. Merge hai bảng khác nguồn mà không chú ý hiệu năng.
3. Đổi kiểu muộn khiến lỗi hiện ra sau khi đã join.
4. Nhầm Append (nối dọc) với Merge (join ngang).

## Mẹo làm bài

Đọc đoạn M từ trên xuống: xác định nguồn, bước nào lọc/nối/đổi kiểu, rồi hỏi "bước nào làm mất folding". Với câu hỏi "tìm bản ghi chỉ có ở bảng A", đáp án là Left anti. Với "nối thêm dòng", đáp án là Append.
