---
title: DAX time intelligence
summary: Yêu cầu của date table, YTD, so sánh kỳ trước, rolling window, YoY và các lỗi thường gặp.
category: Semantic models
level: intermediate
minutes: 8
order: 3
tags: [dax, time intelligence, date table, ytd]
---

# DAX time intelligence

Time intelligence là nhóm hàm làm việc với thời gian: lũy kế từ đầu năm, so sánh kỳ trước, cửa sổ trượt. Chúng hoạt động đúng khi model có **date table** chuẩn; phần lớn lỗi trong đề thi đến từ điểm này.

## Yêu cầu của date table

1. Có cột `Date` kiểu date, **mỗi ngày đúng một lần**, **liên tục** (không thiếu ngày), bao phủ toàn bộ khoảng dữ liệu.
2. **Mark as date table** (hoặc cột Date làm khóa đúng chuẩn) để hàm time intelligence nhận diện.
3. Quan hệ one-to-many từ `Date[Date]` sang cột ngày của fact.
4. Tắt auto date/time để tránh bảng ẩn tạo thêm.
5. Cột Month name nên có Sort by column là MonthNumber.

Trong Direct Lake, "Mark as date table" và quan hệ theo cột ngày vẫn dùng được; auto date/time không hỗ trợ ở Direct Lake on SQL endpoint. Xem [Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake).

Sinh date table bằng DAX hoặc nguồn:

```dax
Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2020, 1, 1 ), DATE ( 2030, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "MonthNumber", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "MMM" ),
    "YearMonth", FORMAT ( [Date], "YYYY-MM" )
)
```

Cách ưu tiên khi dùng lakehouse/warehouse là nạp `dim_date` từ tầng dữ liệu để dùng chung. Xem [Thiết kế star schema](/library/dp600/star-schema-design).

## Các hàm chính

| Hàm | Dùng cho |
| --- | --- |
| `TOTALYTD`, `TOTALQTD`, `TOTALMTD` | Giá trị lũy kế từ đầu năm/quý/tháng |
| `DATESYTD`, `DATESQTD`, `DATESMTD` | Bảng ngày làm filter của CALCULATE |
| `SAMEPERIODLASTYEAR` | Cùng kỳ năm trước |
| `DATEADD` | Dịch kỳ n DAY/MONTH/QUARTER/YEAR |
| `PARALLELPERIOD` | Dịch cả kỳ (cả tháng/quý/năm) |
| `DATESINPERIOD` | Cửa sổ từ một ngày với độ dài cho trước |
| `DATESBETWEEN` | Khoảng ngày tùy chọn |
| `PREVIOUSMONTH`, `PREVIOUSYEAR`... | Kỳ trước đã dựng sẵn |

## Ví dụ

```dax
Sales YTD = TOTALYTD ( [Sales], 'Date'[Date] )

Sales PY  = CALCULATE ( [Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )

YoY % =
VAR cur  = [Sales]
VAR prev = [Sales PY]
RETURN DIVIDE ( cur - prev, prev )

Sales Prev Month = CALCULATE ( [Sales], DATEADD ( 'Date'[Date], -1, MONTH ) )

Rolling 3M =
CALCULATE (
    [Sales],
    DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -3, MONTH )
)

Sales FY YTD = TOTALYTD ( [Sales], 'Date'[Date], "6/30" )   -- năm tài chính kết thúc 30/6
```

Cú pháp đầy đủ là `TOTALYTD(<expr>, <dates> [, <filter>] [, <year_end_date>])`: `year_end_date` là tham số tùy chọn cuối cùng (sau filter), nhận ngày kết thúc năm tài chính; ví dụ trên truyền chuỗi ngày ngay sau `dates`.

## Biến thể và calculation group

Khi cần YTD, PY, YoY cho nhiều measure (Sales, Profit, Qty), đừng nhân bản 3 x 4 measure; dùng calculation group với `SELECTEDMEASURE()`. Xem [Calculation groups](/library/dp600/calculation-groups).

## Kết quả BLANK và vị trí ngày

Time intelligence trả BLANK khi ngoài phạm vi date table. Để chặn hiển thị các kỳ tương lai, so sánh `MAX('Date'[Date])` với ngày dữ liệu cuối cùng của fact. Hãy kiểm tra bằng DAX query với `EVALUATE` trong DAX query view hoặc DAX Studio ([XMLA endpoint và external tools](/library/dp600/xmla-external-tools)).

## Window functions

Với nhu cầu "kỳ trước theo thứ tự" không dựa lịch, dùng `OFFSET`, `WINDOW`, `INDEX`: chúng tính theo vị trí trong tập có thứ tự, hữu ích khi kỳ tài chính không theo lịch chuẩn. Xem [DAX filter context và CALCULATE](/library/dp600/dax-filter-context-calculate).

## Sai lầm thường gặp

1. Dùng cột ngày của fact thay vì cột Date của date table trong `SAMEPERIODLASTYEAR`.
2. Date table thiếu ngày hoặc không được mark.
3. Dùng `DATEADD` với ngày không liên tục.
4. Nhầm `DATESINPERIOD` (bắt đầu từ ngày chỉ định, lùi/tiến) với `PARALLELPERIOD` (cả kỳ).
5. Để auto date/time bật, tạo nhiều bảng ẩn làm model phình.

## Mẹo làm bài

Từ khóa "từ đầu năm" là YTD; "cùng kỳ năm trước" là SAMEPERIODLASTYEAR; "3 tháng gần nhất" là DATESINPERIOD; "so với tháng trước" là DATEADD -1 MONTH; "năm tài chính" là tham số year_end_date. Nếu kết quả sai bất thường, kiểm tra date table trước.
