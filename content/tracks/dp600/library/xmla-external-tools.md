---
title: XMLA endpoint và công cụ ngoài
summary: XMLA read-only và read-write, bật ở đâu, Tabular Editor, DAX Studio, ALM Toolkit, SSMS, Best Practice Analyzer và Semantic Link.
category: Maintain
level: intermediate
minutes: 8
order: 6
tags: [xmla, tabular editor, dax studio, alm toolkit, bpa]
---

# XMLA endpoint và công cụ ngoài

Semantic model trong capacity Fabric/Premium chạy trên engine Analysis Services. **XMLA endpoint** là cửa ngõ giao thức XMLA cho phép công cụ ngoài (Tabular Editor, DAX Studio, SSMS, ALM Toolkit) đọc và ghi metadata, chạy truy vấn và refresh chi tiết.

## Read-only và read-write

| Chế độ | Cho phép | Ghi chú |
| --- | --- | --- |
| Read-only (mặc định) | Truy vấn dữ liệu, metadata, sự kiện, schema | DAX Studio, Excel, Report Builder chỉ cần read |
| Read-write | Deploy, sửa metadata, quản lý partition, refresh theo partition, TMSL, thêm calculation group/OLS bằng công cụ | Capacity admin bật trong cài đặt workload của capacity; áp cho mọi workspace/model trong capacity |

Ngoài ra tenant cần bật **Allow XMLA endpoints and Analyze in Excel with on-premises semantic models** (mặc định bật).

Chuỗi kết nối workspace (tên workspace mã hóa URI):

```text
powerbi://api.powerbi.com/v1.0/<tenant>/<workspace>
```

Lấy bằng Workspace settings, Premium, Workspace Connection. Dùng như tên server Analysis Services.

## Quyền

- Contributor trở lên có quyền ghi model, tương đương database admin của Analysis Services.
- **Build** permission cần cho đọc qua XMLA; RLS vẫn áp cho người chỉ có Build.
- Service principal dùng được cho tự động hóa (PowerShell, Azure Automation), nhưng không là thành viên role RLS/OLS.
- Không đặt được data source credentials qua XMLA: đặt ở Settings của semantic model trong service.

## Không truy cập được qua XMLA

Model live-connection tới Analysis Services hoặc model khác, push dataset, Excel workbook model, và **default semantic model** cũ của lakehouse/warehouse (không sửa được bằng XMLA; Microsoft đã ngừng tự tạo default semantic model từ 05/09/2025).

## Công cụ

| Công cụ | Dùng để | Cần chế độ |
| --- | --- | --- |
| **Tabular Editor** | Sửa model (TOM): measure, calculation group, perspectives, **OLS**, display folder, script C#, **Best Practice Analyzer** | Read-write để ghi |
| **DAX Studio** | Viết/chạy DAX, **query plan**, **Server Timings** (FE/SE), **VertiPaq Analyzer** | Read-only |
| **ALM Toolkit** | So sánh schema và deploy metadata có chọn lọc, **giữ dữ liệu incremental refresh** | Read-write |
| **SSMS** | Truy vấn DAX/MDX, TMSL script, refresh chi tiết | Read-only/read-write |
| **Power BI Desktop** | DAX query view, TMDL view, external tools | |
| **Semantic Link / Labs** (notebook) | Đọc model, chạy DAX, BPA, quản trị hàng loạt bằng Python | |

## Best Practice Analyzer (BPA)

BPA là tập rule quét model: cột không dùng, auto date/time bật, thiếu format, tên không chuẩn, quan hệ Both, calculated column lớn... Chạy trong Tabular Editor hoặc bằng Semantic Link Labs trong notebook để kiểm tra nhiều model tự động.

```python
# Ví dụ với Semantic Link Labs (ý tưởng): chạy BPA cho một model
import sempy_labs as labs
labs.run_model_bpa(dataset="Sales Model", workspace="Sales-Dev")
```

## Thao tác chỉ (hoặc chủ yếu) làm được qua XMLA/công cụ ngoài

- **OLS**, perspectives, translations.
- Quản lý **partition** tùy chỉnh và refresh từng partition (không giới hạn 48 lần/ngày như lịch trong service, không timeout lịch).
- Deploy chỉ metadata mà giữ dữ liệu.
- Thêm nhiều bảng từ cùng bảng nguồn Direct Lake, tạo Direct Lake model bằng tool (compatibility level 1604 trở lên).
- Phân tích VertiPaq (kích thước cột, cardinality).

Lưu ý: ghi bằng XMLA lên model do Desktop tạo yêu cầu enhanced metadata và có thể ngăn tải ngược file PBIX; hãy dùng PBIP/Git để quản lý nguồn. Xem [Git integration và deployment pipelines](/library/dp600/git-deployment-pipelines).

## Khi model lớn

Bật **large semantic model storage format** để write qua XMLA nhanh hơn, đặc biệt model trên 1 GB sau nén. Xem [Incremental refresh và aggregations](/library/dp600/incremental-refresh-aggregations).

## Chẩn đoán hiệu năng

DAX Studio, Performance Analyzer và query insights được trình bày trong [Performance tuning](/library/dp600/performance-tuning). Mọi kết nối XMLA bên ngoài đều ghi vào audit log (Connect, Refresh, Create, Edit, Delete từ external application).

## Sai lầm thường gặp

1. Dùng Tabular Editor ghi model khi XMLA đang read-only.
2. Publish lại PBIX để "đổi metadata" làm mất partition và dữ liệu.
3. Mong sửa default semantic model cũ của lakehouse bằng XMLA.
4. Nghĩ DAX Studio cần quyền ghi.
5. Cố đặt credentials bằng TMSL.

## Mẹo làm bài

"OLS" hoặc "calculation group nâng cao" gợi ý Tabular Editor. "Query plan, Server Timings, VertiPaq" là DAX Studio. "Deploy metadata nhưng giữ partition" là ALM Toolkit. "Kiểm tra hàng loạt best practice" là BPA hoặc Semantic Link Labs.
