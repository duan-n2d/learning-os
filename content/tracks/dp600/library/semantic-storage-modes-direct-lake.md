---
title: Storage modes và Direct Lake
summary: Import, DirectQuery, Dual, Direct Lake (on OneLake và on SQL endpoint), fallback, guardrails, composite model và tiêu chí chọn.
category: Semantic models
level: intermediate
minutes: 10
order: 1
tags: [direct lake, storage mode, import, directquery, composite]
---

# Storage modes và Direct Lake

Storage mode là thuộc tính của **từng bảng** trong semantic model. Chọn đúng storage mode là câu hỏi quen thuộc của domain "Implement and manage semantic models".

## Bốn chế độ

| Chế độ | Dữ liệu ở đâu | Tốc độ | Độ tươi | Ghi chú |
| --- | --- | --- | --- | --- |
| Import | Nạp vào VertiPaq | Nhanh nhất | Theo lịch refresh | Mọi connector, đầy đủ tính năng, mọi license |
| DirectQuery | Ở nguồn, truy vấn mỗi lần | Phụ thuộc nguồn | Luôn mới | Hạn chế tính năng DAX/model |
| Dual | Vừa cache vừa truy vấn trực tiếp | Tùy ngữ cảnh | Tùy | Dùng cho dimension trong composite model |
| Direct Lake | Delta/Parquet trong OneLake, nạp cột vào bộ nhớ khi cần | Gần Import | Reframe nhanh | Chỉ capacity Fabric |

Model có bảng ở nhiều storage mode gọi là **composite model**. Quan hệ giữa hai nguồn khác nhau là *limited relationship*.

## Direct Lake hoạt động thế nào

1. Dữ liệu nằm ở bảng Delta trong OneLake (lakehouse, warehouse, mirrored database...).
2. Khi truy vấn, engine VertiPaq nạp các **cột cần dùng** từ file Parquet (transcoding).
3. **Refresh = framing**: chỉ đọc metadata của phiên bản Delta mới nhất và cập nhật tham chiếu file; mất vài giây, không copy dữ liệu.
4. **Automatic updates** (setting "Keep your Direct Lake data up to date", bật mặc định) tự reframe các bảng có thay đổi ở nguồn; tắt nếu cần chờ ETL xong rồi mới refresh thủ công/theo lịch/qua API.

Direct Lake hợp với gold layer của medallion, dữ liệu rất lớn và khi bạn muốn tránh sao chép toàn bộ như Import.

## Hai biến thể

| | Direct Lake on OneLake | Direct Lake on SQL analytics endpoint |
| --- | --- | --- |
| Nguồn | Một hoặc nhiều item Fabric có Delta | Một nguồn có SQL endpoint |
| Fallback DirectQuery | **Không** | **Có** (có thể tắt) |
| Composite với Import | Có (web modeling); DirectQuery qua XMLA | Không trộn trực tiếp với DirectQuery/Dual |
| SQL RLS của endpoint | Không áp (đọc file Delta) | Có, nhưng gây fallback hoặc lỗi nếu tắt fallback |
| SQL view | Không tạo bảng từ non-materialized view | Hỗ trợ nhưng fallback DirectQuery |
| Calculated column/table | Có (preview, giới hạn) | Không (trừ calculation group, field parameter) |
| Deployment pipeline rules | Dùng M parameters và parameter rules | Data source rules được hỗ trợ |

Thuộc tính **DirectLakeBehavior** (cho on SQL endpoint): `Automatic` (mặc định, cho fallback), `DirectLakeOnly` (không fallback, lỗi nếu không thể), `DirectQueryOnly`.

## Khi nào fallback (on SQL endpoint)

- Bảng nguồn là SQL view.
- Endpoint/warehouse dùng SQL granular security (RLS, CLS).
- Vượt **guardrails** của SKU: số file Parquet, row group, số dòng/bảng, kích thước model.
- Bảng chưa được xử lý (unprocessed), thường sau khi tạo bằng XMLA mà chưa refresh.

Với on OneLake, vượt guardrail thì **refresh lỗi** và model không truy vấn được cho tới khi tối ưu lại bảng Delta. Cách xử lý chung: `OPTIMIZE`, gom file nhỏ, bật V-Order, rồi mới cân nhắc nâng SKU. Xem [Performance tuning](/library/dp600/performance-tuning).

## Giới hạn quan trọng

- Chỉ hoạt động với capacity Fabric; không tạo trong My workspace; workspace model phải cùng region với nguồn.
- Không hỗ trợ kiểu complex (struct, array, map), binary, GUID; chuỗi tối đa 32.764 ký tự; không NaN.
- Cột one-side của quan hệ phải duy nhất, kiểu khớp nhau.
- Không dùng gateway; user-defined hierarchy không hỗ trợ ở MDX client như Excel.
- RLS của semantic model dùng được, nên dùng **fixed identity** cloud connection. Xem [RLS, OLS, CLS](/library/dp600/rls-ols-cls).
- Tool XMLA cần compatibility level 1604 trở lên.

## Chọn storage mode

```text
Cần nguồn ngoài Fabric bất kỳ, Power Query trong model  -> Import
Nguồn rất lớn / bắt buộc real-time từ database          -> DirectQuery (cân nhắc aggregations)
Dữ liệu đã ở Delta trong OneLake, cần quy mô + tốc độ   -> Direct Lake
Cần trộn nhiều nguồn Fabric và Import                    -> Direct Lake on OneLake (composite)
Dimension nhỏ nằm cạnh fact DirectQuery                  -> Dual
```

Import cũng có thể bật **OneLake integration** để ghi bảng thành Delta trong OneLake mà không thiết kế lại pipeline.

## Large semantic model storage format

Cho model Import rất lớn: bật ở Settings của semantic model (cần Fabric/Premium); hỗ trợ partition và refresh qua XMLA. Liên quan [Incremental refresh và aggregations](/library/dp600/incremental-refresh-aggregations).

## Sai lầm thường gặp

1. Cho rằng Direct Lake on OneLake cũng fallback DirectQuery.
2. Dựa vào SQL RLS để bảo vệ Direct Lake on OneLake.
3. Tạo model bằng XMLA nhưng quên refresh nên bảng ở trạng thái unprocessed.
4. Dùng Direct Lake với Pro license.

## Mẹo làm bài

Thấy "SQL view", "warehouse SQL RLS", "vượt số file Parquet" thì nghĩ fallback của Direct Lake on SQL endpoint. Thấy "nhiều nguồn Fabric trong một model" hay "không muốn fallback" thì nghĩ on OneLake. Thấy "refresh chỉ vài giây, không copy dữ liệu" là framing.
