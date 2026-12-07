---
title: Chi phí và lựa chọn compute
summary: All-purpose, jobs compute, serverless, SQL warehouse và Photon; cách chọn đúng loại compute và giảm chi phí.
category: Platform
level: beginner
minutes: 7
order: 3
tags: [compute, serverless, cost, photon]
---

# Chi phí và lựa chọn compute

## Chi phí gồm những gì

Chi phí Databricks gồm **DBU** (đơn vị xử lý, đơn giá khác nhau theo loại compute và tier) cộng chi phí hạ tầng cloud (VM, storage, mạng) khi dùng classic compute. Serverless gộp thành giá theo mức sử dụng, không có VM bạn tự trả riêng. Để theo dõi, dùng bảng `system.billing.usage`, đặt **tag** trên cluster/job và dùng budget alert.

```sql
SELECT usage_date, sku_name, SUM(usage_quantity) AS dbus
FROM system.billing.usage
WHERE usage_date >= current_date() - INTERVAL 30 DAYS
GROUP BY usage_date, sku_name
ORDER BY usage_date;
```

## Hai nhóm compute

**Classic compute** chạy trong tài khoản cloud của bạn (compute plane của khách hàng). Bạn chọn loại instance, số worker, runtime, autoscaling. **Serverless compute** chạy trong tài khoản của Databricks, bạn không quản lý cluster, khởi động rất nhanh và tự co giãn.

## Chọn loại compute

| Nhu cầu | Lựa chọn | Lý do |
|---|---|---|
| Phát triển, thử nghiệm notebook | All-purpose compute (hoặc serverless notebook) | Tương tác, restart được |
| Job production theo lịch | Jobs compute hoặc serverless jobs | Tạo cho run, tự huỷ; đơn giá DBU thấp hơn all-purpose |
| Pipeline Lakeflow | Serverless (khuyến nghị) hoặc classic với autoscaling | Ít vận hành |
| SQL, dashboard, BI qua JDBC/ODBC | SQL warehouse | Tối ưu SQL, dùng Photon |
| Cần cấu hình đặc biệt (thư viện, init script, GPU) | Classic compute | Kiểm soát đầy đủ |

Điểm đề thi thích hỏi: **job production không nên chạy trên all-purpose cluster dùng chung**; job cluster hoặc serverless rẻ hơn và cô lập hơn.

## Access mode

Với Unity Catalog, compute dùng **standard** (nhiều người dùng, có cô lập) hoặc **dedicated** (gán cho một người dùng hoặc nhóm). Chế độ legacy "no isolation shared" không dùng được Unity Catalog. Hãy chọn standard khi nhiều analyst dùng chung và vẫn cần quyền UC được áp dụng.

## Photon

Photon là query engine vectorized viết bằng C++, tương thích Spark API, tăng tốc SQL và DataFrame mà **không cần sửa code**. Bật trên cluster bằng lựa chọn runtime Photon; SQL warehouse và serverless đã dùng Photon. Photon tính DBU cao hơn, nhưng workload nặng về join, aggregation, scan Delta thường chạy nhanh đến mức tổng chi phí thấp hơn.

## Giảm chi phí: danh sách kiểm tra

1. **Auto-termination** cho all-purpose cluster (ví dụ 30-60 phút không hoạt động).
2. **Autoscaling** với khoảng min-max hợp lý thay vì cố định số worker lớn.
3. **Jobs compute hoặc serverless** cho workload định kỳ.
4. **Incremental processing**: Auto Loader `availableNow`, streaming table thay vì tính lại toàn bộ.
5. **Bảo trì bảng**: bật predictive optimization hoặc lên lịch `OPTIMIZE`; file nhỏ làm đọc chậm và tốn compute.
6. **Chọn runtime LTS** và pool khi cần khởi động nhanh, tránh trả tiền cho thời gian chờ.
7. **Tag và budget** để gán chi phí cho team.
8. Dùng **SQL warehouse** (auto stop) cho BI thay vì cluster đa dụng.

```python
# Ví dụ cấu hình cluster job tối giản (Jobs API, dạng dict)
new_cluster = {
    "spark_version": "15.4.x-scala2.12",     # runtime LTS, chọn bản hiện hành
    "node_type_id": "i3.xlarge",             # tuỳ cloud
    "autoscale": {"min_workers": 2, "max_workers": 8},
    "custom_tags": {"team": "data-eng", "env": "prod"},
}
```

Giá trị `spark_version` và `node_type_id` chỉ minh hoạ; chọn bản và loại instance hiện có trong workspace của bạn.

## Lỗi thường gặp

- Để all-purpose cluster chạy qua đêm mà không auto-terminate.
- Dùng serverless hoặc classic cho mọi thứ mà không so sánh tải thực tế.
- Nhầm Photon là thứ phải viết lại code.
- Cho analyst chạy BI trên cluster đa dụng thay vì SQL warehouse.

Xem thêm [Jobs và Workflows](/library/databricks-de/jobs-and-workflows) về cluster dùng chung trong job và [Medallion architecture](/library/databricks-de/medallion-architecture) về xử lý incremental theo lớp.

## When not to use this approach

Do not choose compute from one fastest run or from a table-size rule of thumb. If queueing, startup, concurrency, and scan dominate different workloads, separate those signals and compare the workload objective and cost unit.

## Worked example

For a dashboard with 40 concurrent readers and a nightly batch, record queue time, execution time, concurrency, and usage separately for each workload. A setting that helps the batch but breaches interactive p95 is not a blanket improvement.
