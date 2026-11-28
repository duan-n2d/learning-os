---
title: Monitoring hub, Capacity Metrics và throttling
summary: Theo dõi hoạt động bằng Monitoring hub, workspace monitoring, Capacity Metrics app; CU, smoothing, throttling và cách phản ứng.
category: Maintain
level: intermediate
minutes: 8
order: 7
tags: [monitoring, capacity metrics, throttling, smoothing, cu]
---

# Monitoring hub, Capacity Metrics và throttling

Một giải pháp analytics không chỉ cần xây đúng mà còn phải **vận hành ổn định**. Bài này gom các công cụ theo dõi hoạt động và tài nguyên mà đề thi hay hỏi.

## Công cụ theo dõi

| Công cụ | Trả lời câu hỏi | Ai dùng |
| --- | --- | --- |
| **Monitoring hub** | Refresh/pipeline/notebook/Spark job nào chạy, thành công hay lỗi, bao lâu? | Developer, admin |
| **Workspace monitoring** | Log chi tiết của workspace (truy vấn model, refresh, Spark) trong một Eventhouse, truy vấn bằng KQL | Admin, developer |
| **Fabric Capacity Metrics app** | Capacity dùng bao nhiêu CU, item nào nặng, có throttling không? | Capacity admin |
| **Query insights** (Warehouse) | Truy vấn nào chậm hoặc chạy nhiều? | DBA, developer |
| **Performance Analyzer / DAX Studio** | Visual/DAX nào chậm? | Report/model developer |
| **Audit log** (Purview) | Ai làm gì với item (xem, share, export)? | Security, compliance |
| **Lineage / impact analysis** | Ai bị ảnh hưởng khi đổi item? | Owner |

Monitoring hub cho phép lọc theo trạng thái, loại item, thời gian, người chạy; xem trang chi tiết run để đọc lỗi. Với notebook có thêm Spark monitoring. Xem [Performance tuning](/library/dp600/performance-tuning).

## Capacity Unit và smoothing

Mọi hoạt động tiêu tốn **Capacity Unit (CU)**. Để tránh một đợt tải đột biến làm hệ thống chặn ngay, Fabric **smoothing** việc tiêu thụ:

| Loại hoạt động | Ví dụ | Smoothing |
| --- | --- | --- |
| Interactive | Truy vấn report, DAX, truy vấn SQL của người dùng | Dàn trong tối thiểu 5 phút |
| Background | Refresh, Spark job, pipeline, dataflow | Dàn trong 24 giờ |

Nhờ đó, một job Spark nặng chạy ban đêm không đẩy capacity vào throttling ngay lập tức, nhưng nếu tiêu thụ liên tục vượt mức thì "nợ" CU tích lũy.

## Throttling

Khi tiêu thụ vượt mức cho phép sau smoothing, hệ thống áp dụng các mức phản ứng: trễ thao tác interactive, từ chối interactive, rồi từ chối background. Triệu chứng người dùng: report chậm bất thường, refresh/notebook bị từ chối hoặc xếp hàng.

Cách phản ứng:
1. Mở **Capacity Metrics app** xem thời điểm và item gây tải.
2. Chuyển job nặng sang khung giờ ít người dùng hoặc tối ưu (OPTIMIZE, incremental refresh, giảm DAX nặng).
3. Nâng SKU hoặc scale tạm thời (F SKU có thể pause/resume và đổi kích thước).
4. Tách workload ra capacity riêng.

Không phải lúc nào cũng nâng SKU: nhiều trường hợp nguyên nhân là một truy vấn DAX/Spark kém hiệu quả.

## Direct Lake và capacity

Direct Lake có guardrails theo SKU (số file Parquet, row group, số dòng/bảng, kích thước model) và giới hạn bộ nhớ. Vượt giới hạn gây fallback (on SQL endpoint) hoặc refresh lỗi (on OneLake). Xem [Storage modes và Direct Lake](/library/dp600/semantic-storage-modes-direct-lake).

## Mirroring và chi phí

Compute dùng để replicate dữ liệu mirror vào OneLake không tính vào CU của capacity; dung lượng lưu trữ mirror được miễn phí đến hạn mức theo SKU; truy vấn dữ liệu mirror vẫn tốn CU. Xem [Dataflows, pipelines và notebooks](/library/dp600/dataflows-pipelines-notebooks).

## Giám sát pipeline và refresh trong thực tế

- Đặt cảnh báo khi pipeline thất bại (activity gửi mail/Teams khi lỗi, hoặc Activator).
- Theo dõi refresh history của semantic model; với Direct Lake, tab Direct Lake liệt kê lỗi refresh liên quan.
- Dùng Monitoring hub để so sánh thời lượng chạy qua các ngày và phát hiện suy giảm.
- Quan sát số file nhỏ và kích thước bảng Delta để lên lịch OPTIMIZE/VACUUM.

## Sai lầm thường gặp

1. Nâng SKU ngay mà không tìm item gây tải.
2. Nhầm Monitoring hub (hoạt động) với Capacity Metrics (tiêu thụ CU).
3. Nghĩ smoothing xóa bỏ tải: nó chỉ dàn tải theo thời gian.
4. Dùng audit log để phân tích hiệu năng (nó ghi hoạt động người dùng).
5. Quên rằng truy vấn trên dữ liệu mirror vẫn tốn CU.

## Mẹo làm bài

"Item nào dùng nhiều CU nhất theo thời gian" là Capacity Metrics app. "Pipeline nào lỗi đêm qua" là Monitoring hub. "Truy vấn warehouse nào chậm" là query insights. "Ai đã export dữ liệu" là audit log. Nếu đề hỏi hành động đầu tiên khi bị throttling, ưu tiên điều tra và tối ưu trước khi nâng SKU.
