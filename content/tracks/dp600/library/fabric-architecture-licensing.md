---
title: Kiến trúc Fabric, capacity và licensing
summary: Fabric gồm những workload nào, OneLake nằm ở đâu, capacity F SKU và license người dùng quyết định điều gì.
category: Maintain
level: beginner
minutes: 9
order: 1
tags: [fabric, capacity, licensing, onelake]
---

# Kiến trúc Fabric, capacity và licensing

Microsoft Fabric là nền tảng analytics SaaS gom data engineering, data factory, data warehouse, real-time intelligence, data science và Power BI vào một sản phẩm. Điểm cốt lõi cho kỳ thi: **mọi workload đều đọc và ghi vào cùng một nơi lưu trữ là OneLake**, dưới dạng Delta Parquet. Đề thi hay hỏi bạn chọn item nào, cấp quyền ra sao và cần license gì.

## Các lớp của Fabric

| Lớp | Là gì | Ví dụ |
| --- | --- | --- |
| Tenant | Phạm vi tổ chức, có một OneLake | Công ty Contoso |
| Capacity | Tài nguyên tính toán dùng chung (đo bằng CU) | F64, Trial |
| Workspace | Container chứa item, gắn đúng một capacity | "Sales-Dev" |
| Item | Lakehouse, Warehouse, Eventhouse, semantic model, pipeline, notebook... | Lakehouse "Gold" |

Dữ liệu nằm ở OneLake; **compute** của mọi workload chạy trên capacity mà workspace được gán. Đổi capacity của workspace thì item dùng tài nguyên của capacity mới.

## Capacity và SKU

- **F SKU** (F2 đến F8192) mua qua Azure, tính tiền theo giờ hoặc mua reserved. Có thể pause/resume và scale lên xuống.
- **P SKU** (Power BI Premium) đang bị loại dần, dự án mới nên dùng F SKU.
- **Trial** dùng thử Fabric đầy đủ trong thời gian giới hạn.
- Đơn vị đo là **Capacity Unit (CU)**; hoạt động *interactive* (truy vấn report) và *background* (refresh, Spark, pipeline) được smoothing khác nhau. Xem thêm [Monitoring và capacity](/library/dp600/monitoring-capacity).

## License người dùng: điểm hay bị hỏi

Quy tắc cần nhớ:

| Tình huống | Cần gì |
| --- | --- |
| Xem report Power BI trong workspace thuộc **F64 trở lên** (hoặc P SKU) | Free license là đủ |
| Xem report trong workspace thuộc capacity **nhỏ hơn F64** | Power BI Pro hoặc PPU |
| Tạo, publish nội dung Power BI vào workspace dùng chung | Pro (hoặc PPU) |
| Dùng tính năng Fabric (lakehouse, Direct Lake...) | Workspace phải thuộc capacity Fabric |

Direct Lake **chỉ** chạy với capacity Fabric (F SKU, Trial, P SKU), không chạy với Pro/PPU thuần. Import và DirectQuery thì dùng được với mọi license.

## Workload và item chính

- **Lakehouse**: file + bảng Delta, Spark, SQL analytics endpoint chỉ đọc. Xem [Lakehouse vs Warehouse vs Eventhouse](/library/dp600/lakehouse-warehouse-eventhouse).
- **Warehouse**: T-SQL đầy đủ, multi-table transaction.
- **Eventhouse**: KQL cho streaming/time-series. Xem [KQL và Real-Time Intelligence](/library/dp600/kql-real-time-intelligence).
- **Data Factory**: pipeline, Dataflow Gen2, Copy job, mirroring. Xem [Dataflows vs pipelines vs notebooks](/library/dp600/dataflows-pipelines-notebooks).
- **Semantic model và report**: tầng BI, gồm cả Direct Lake. Xem [Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake).

## Workspace, domain và tenant settings

Workspace là ranh giới phân quyền cơ bản (roles Admin, Member, Contributor, Viewer, xem [Workspace roles và item permissions](/library/dp600/workspace-roles-item-permissions)). **Domain** nhóm nhiều workspace theo lĩnh vực nghiệp vụ để quản trị phân tán. Nhiều tính năng (certification, export, XMLA, Git) được bật/tắt ở **tenant settings** hoặc **capacity settings** bởi admin; khi một tình huống nói "tính năng không có", hãy nghĩ tới setting bị tắt.

## Identity và kết nối an toàn

- **Workspace identity**: service principal gắn với workspace, dùng với trusted workspace access để vào ADLS Gen2 có firewall mà không cần secret. Chỉ Admin tạo được.
- **Data gateway**: nguồn on-premises cần on-premises data gateway (hoặc VNet data gateway) trong connection.
- Với shortcut ngoài (S3, ADLS), credential của connection được dùng khi tạo shortcut.

## Sai lầm thường gặp

1. Nghĩ Free license xem được report ở mọi capacity: chỉ từ F64 trở lên.
2. Nghĩ Direct Lake chạy trên workspace Pro không capacity.
3. Nhầm "capacity" với "workspace": capacity là tài nguyên, workspace là container.
4. Nghĩ đổi SKU làm đổi mô hình bảo mật: nó chỉ đổi tài nguyên, không đổi quyền.

## Mẹo làm bài

Khi đề cho tình huống "ai cần license nào", tìm hai yếu tố: kích thước capacity (có đạt F64?) và việc người dùng tạo hay chỉ xem. Khi đề hỏi "tính năng nào cần capacity Fabric", đáp án thường là Direct Lake, lakehouse, warehouse, notebook.
