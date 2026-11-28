---
title: DAX filter context và CALCULATE
summary: Row context, filter context, context transition, các modifier của CALCULATE, iterator, biến và các mẫu viết measure hiệu quả.
category: Semantic models
level: intermediate
minutes: 10
order: 2
tags: [dax, calculate, filter context, iterator, variables]
---

# DAX: filter context và CALCULATE

DAX khó ở chỗ cùng một biểu thức cho kết quả khác nhau tùy **context**. Nắm chắc bốn khái niệm dưới đây là đủ để làm tốt phần DAX của đề thi.

## Row context và filter context

| Khái niệm | Là gì | Xuất hiện ở |
| --- | --- | --- |
| Row context | "Dòng hiện tại" khi duyệt bảng | Calculated column, iterator (SUMX...) |
| Filter context | Tập filter xác định dòng nào tham gia | Slicer, hàng/cột của visual, đối số của CALCULATE |
| Context transition | Row context đổi thành filter context | CALCULATE hoặc gọi measure trong row context |

```dax
-- Calculated column: SUM không có context transition -> mọi khách cùng một tổng
Total Wrong = SUM ( Sales[Amount] )
-- Bọc CALCULATE: row context của khách hiện tại thành filter
Total Right = CALCULATE ( SUM ( Sales[Amount] ) )
```

## CALCULATE

`CALCULATE(<biểu thức>, <filter>...)` tính biểu thức trong filter context đã sửa. Filter boolean trên một cột thay thế filter hiện có trên cột đó.

```dax
Sales Red = CALCULATE ( [Sales], 'Product'[Color] = "Red" )

% of All Products =
DIVIDE ( [Sales], CALCULATE ( [Sales], REMOVEFILTERS ( 'Product' ) ) )

% of Category =
DIVIDE ( [Sales], CALCULATE ( [Sales], ALLEXCEPT ( 'Product', 'Product'[Category] ) ) )
```

| Hàm | Tác dụng |
| --- | --- |
| `ALL` / `REMOVEFILTERS` | Bỏ filter (cả bảng hoặc cột chỉ định) |
| `ALLEXCEPT` | Bỏ mọi filter của bảng trừ các cột liệt kê |
| `ALLSELECTED` | Bỏ filter trong visual nhưng giữ filter bên ngoài (slicer) |
| `KEEPFILTERS` | Giữ filter cũ và giao với filter mới |
| `USERELATIONSHIP` | Kích hoạt quan hệ inactive |
| `TREATAS` | Áp tập giá trị làm filter lên cột khác |
| `CROSSFILTER` | Đổi hướng lọc của quan hệ trong biểu thức |

Tránh `FILTER(bảng_lớn, ...)` làm đối số khi điều kiện chỉ là boolean trên cột: `CALCULATE([Revenue], 'Product'[Color] = "Red")` nhanh hơn `CALCULATE([Revenue], FILTER(Sales, RELATED('Product'[Color]) = "Red"))` vì được tối ưu thành filter cột thay vì duyệt từng dòng fact.

## Iterator

Hàm có hậu tố X duyệt từng dòng, tính biểu thức trong row context rồi gộp:

```dax
Revenue = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )
Avg Order = AVERAGEX ( VALUES ( Sales[OrderId] ), [Sales] )
Rank = RANKX ( ALL ( 'Product'[Name] ), [Sales], , DESC, Dense )
```

`SUM(Sales[Quantity] * Sales[UnitPrice])` sai cú pháp vì SUM chỉ nhận một cột. `RANKX` có tham số xử lý hòa: Skip (1,2,2,4) hay Dense (1,2,2,3).

## Biến

```dax
YoY % =
VAR cur  = [Sales]
VAR prev = CALCULATE ( [Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN DIVIDE ( cur - prev, prev )
```

Biến chỉ tính một lần theo context tại chỗ khai báo, giúp hiệu năng, dễ đọc, dễ debug. `DIVIDE` xử lý chia cho 0.

## Hàm bảng, thông tin và windowing

```dax
Selected Year = SELECTEDVALUE ( 'Date'[Year], "Nhiều năm" )

-- Window function: so sánh với kỳ trước theo thứ tự
Prev Month =
CALCULATE ( [Sales], OFFSET ( -1, ALLSELECTED ( 'Date'[YearMonth] ), ORDERBY ( 'Date'[YearMonth] ) ) )
```

- Information functions: `ISBLANK`, `ISINSCOPE` (trong matrix có cấp hierarchy), `HASONEVALUE`, `ISFILTERED`.
- `RELATED` (từ phía many lấy phía one), `RELATEDTABLE`, `LOOKUPVALUE`, `SUMMARIZECOLUMNS`, `ADDCOLUMNS`, `TREATAS`.
- Window functions `OFFSET`, `INDEX`, `WINDOW` tính theo vị trí trong partition có thứ tự.
- `USERPRINCIPALNAME()` dùng cho RLS động ([RLS, OLS, CLS](/library/dp600/rls-ols-cls)).

## DAX query

```dax
DEFINE
  MEASURE Sales[Total] = SUM ( Sales[Amount] )
EVALUATE
  SUMMARIZECOLUMNS ( 'Product'[Category], "Total", [Total] )
```

`EVALUATE` trả bảng, `DEFINE` khai báo measure cục bộ; dùng trong DAX query view và DAX Studio ([XMLA endpoint và external tools](/library/dp600/xmla-external-tools)).

## Hiệu năng

- Dùng biến, tránh iterator lồng nhau trên bảng lớn.
- Formula Engine đơn luồng, Storage Engine đa luồng: logic phức tạp đẩy việc vào FE và chậm. Phân tích bằng Server Timings trong DAX Studio. Xem [Performance tuning](/library/dp600/performance-tuning).

## Sai lầm thường gặp

1. Dùng `ALL('Product')` khi chỉ muốn bỏ filter Category (làm mất filter các cột khác của Product).
2. Quên context transition trong calculated column.
3. Dùng `FILTER` cả bảng fact làm đối số CALCULATE.
4. Nhầm `SUMMARIZE` (chỉ nhóm) với `SUMMARIZECOLUMNS`/`ADDCOLUMNS` khi cần thêm cột tính.

## Mẹo làm bài

Khi đề hỏi "tỷ trọng so với tổng", tìm xem cần bỏ filter ở cột hay cả bảng (REMOVEFILTERS cột hay bảng, ALLEXCEPT). Với "kết quả giống nhau cho mọi dòng trong calculated column", nghĩ tới context transition. Với "rolling", "kỳ trước", xem [DAX time intelligence](/library/dp600/dax-time-intelligence).
