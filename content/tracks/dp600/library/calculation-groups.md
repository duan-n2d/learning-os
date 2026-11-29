---
title: Calculation groups, dynamic format string và field parameters
summary: Dùng calculation group để tránh nhân bản measure, dynamic format string để đổi định dạng và field parameter để người dùng chọn field động.
category: Semantic models
level: intermediate
minutes: 8
order: 4
tags: [calculation group, field parameter, dynamic format string, tabular editor]
---

# Calculation groups, dynamic format string và field parameters

Ba tính năng này cùng giải quyết bài toán "một model, nhiều biến thể hiển thị" nhưng theo cách khác nhau. Đề thi hay đặt bạn vào tình huống và hỏi chọn tính năng nào.

## Calculation group

Calculation group là một bảng đặc biệt chứa các **calculation item**. Mỗi item là một biểu thức DAX dùng `SELECTEDMEASURE()` để áp logic lên bất kỳ measure nào người dùng đang chọn.

Bài toán: có 3 measure (Sales, Profit, Qty), cần thêm YTD, PY, YoY cho cả ba. Không dùng calculation group, bạn phải viết 3 x 4 = 12 measure. Có calculation group "Time Calc" với 4 item thì chỉ cần 4 item.

```dax
-- Calculation item: Current
SELECTEDMEASURE ()

-- Calculation item: YTD
CALCULATE ( SELECTEDMEASURE (), DATESYTD ( 'Date'[Date] ) )

-- Calculation item: PY
CALCULATE ( SELECTEDMEASURE (), SAMEPERIODLASTYEAR ( 'Date'[Date] ) )

-- Calculation item: YoY %
VAR cur  = SELECTEDMEASURE ()
VAR prev = CALCULATE ( SELECTEDMEASURE (), SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN DIVIDE ( cur - prev, prev )
```

Đặt cột của calculation group (ví dụ `Time Calc[Name]`) lên slicer hoặc cột matrix để người dùng chọn biến thể.

### Quy tắc cần nhớ

- Tạo bằng Power BI Desktop (model view hoặc TMDL view) hoặc Tabular Editor/công cụ XMLA. Xem [XMLA endpoint và external tools](/library/dp600/xmla-external-tools).
- Khi nhiều calculation group cùng áp, **precedence** quyết định thứ tự đánh giá.
- Model có calculation group phải bật thuộc tính "discourage implicit measures" (Power BI sẽ hỏi bật khi tạo; implicit measure bị chặn vì calculation item chỉ áp cho explicit measure).
- Direct Lake: calculation group được hỗ trợ (chúng tạo calculated table ngầm), kể cả với Direct Lake on SQL endpoint.
- Biểu thức format cho từng item có thể dùng **format string expression**.

## Dynamic format string

Đổi định dạng hiển thị theo ngữ cảnh mà không đổi giá trị.

```dax
-- Format string cho calculation item YoY %: luôn là phần trăm
"0.0%;-0.0%"

-- Format string động cho measure: hiển thị triệu khi giá trị lớn
VAR v = SELECTEDMEASURE ()
RETURN IF ( ABS ( v ) >= 1000000, "#,0.0,,\M", "#,0" )
```

Tính năng này giải quyết tình huống "Sales hiển thị triệu, nhưng YoY % hiển thị phần trăm khi cùng dùng calculation group". Không dùng nó để biến đổi giá trị.

## Field parameter

Field parameter là bảng tính toán cho phép người dùng chọn **field** (measure hoặc cột) hiển thị trên visual bằng slicer.

| Nhu cầu | Dùng |
| --- | --- |
| Áp cùng logic (YTD, PY) cho nhiều measure | Calculation group |
| Đổi định dạng theo ngữ cảnh | Dynamic format string |
| Người dùng chọn measure/cột hiển thị trên trục | Field parameter |
| Nhóm field cho từng đối tượng người dùng | Perspective |
| Ẩn đối tượng khỏi người dùng (bảo mật) | OLS ([RLS, OLS, CLS](/library/dp600/rls-ols-cls)) |

Field parameter tạo ra bảng tính toán; với Direct Lake on SQL endpoint, loại bảng này vẫn được phép như ngoại lệ của quy tắc "không calculated table".

## Perspectives và display folders

Perspective là tập con hiển thị của model (không phải bảo mật). Display folder gom measure trong field list. Cả hai thiết lập tốt nhất bằng Tabular Editor.

## Kiểm thử và Best Practice

- Kiểm tra từng item trên một matrix có Sales, Profit, Qty.
- Chạy Best Practice Analyzer để tìm lỗi format, tên, measure không dùng. Xem [XMLA endpoint và external tools](/library/dp600/xmla-external-tools).
- Calculation item dùng `SAMEPERIODLASTYEAR` cần date table chuẩn: xem [DAX time intelligence](/library/dp600/dax-time-intelligence).

## Sai lầm thường gặp

1. Nhân bản measure thay vì dùng calculation group.
2. Dùng calculation group khi người dùng chỉ muốn đổi measure trên trục (đây là field parameter).
3. Mong dynamic format string đổi giá trị số.
4. Quên rằng implicit measure bị chặn (discourage implicit measures bắt buộc bật) khi có calculation group.
5. Nhầm perspective với bảo mật.

## Mẹo làm bài

"Áp logic cho nhiều measure" là calculation group. "Slicer chọn measure để vẽ" là field parameter. "Đổi định dạng hiển thị" là dynamic format string. "Ẩn cột khỏi một nhóm người dùng" là OLS, không phải perspective.
