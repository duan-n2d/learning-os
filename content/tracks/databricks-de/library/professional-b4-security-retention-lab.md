---
title: "Professional B4: Kiểm soát truy cập, audit và retention"
summary: "Lab theo đường đi của dữ liệu nhạy cảm qua identity, workspace binding, cloud storage, sharing, audit và xóa có bằng chứng."
category: Databricks Professional
level: Advanced
minutes: 35
order: 41
tags:
  - security
  - privacy
  - retention
  - unity-catalog
---

# Mục tiêu

Một thao tác `DELETE` không tự chứng minh dữ liệu đã biến mất khỏi mọi nơi. Bài này ghép access control với data lineage, audit, bản sao, time travel và retention để tạo một quy trình có bằng chứng.

## 1. Tách người dùng, workload và cloud identity

Người dùng nên được cấp quyền qua group có owner; workload dùng service principal có vòng đời độc lập với người tạo job. Storage credential đại diện cho identity phía cloud; external location ghép credential với URI được quản lý; volume/object privilege lại là quyền trong Unity Catalog. Mỗi lớp có thể từ chối truy cập riêng.

Khi job đọc được một Delta table nhưng không thể đọc file từ volume, không kết luận cần mở quyền bucket. Kiểm lần lượt: workspace/metastore binding, `USE CATALOG`, `USE SCHEMA`, volume privilege (`READ VOLUME` hoặc `WRITE VOLUME` theo thao tác), external location/storage credential, rồi cloud IAM policy và network path. Thử lại từng bước với principal của job, không dùng quyền admin của người viết notebook làm oracle.

## 2. Workspace binding là một ranh giới riêng

Catalog binding có thể giới hạn workspace được phép truy cập và có thể chỉ cho phép read-only. Nếu user có `SELECT` nhưng workspace không nằm trong binding, grant table không đủ. Do đó test access matrix phải có workspace như một chiều độc lập, cùng principal, object và operation.

```text
principal              workspace    catalog binding    object grants    expected
analytics-readers      analytics    read-write         read             allow
analytics-readers      dev           absent             read             deny
sales-refresh          prod          read-write         write            allow
sales-refresh          analytics    absent             write            deny
```

Bảng trên là oracle minh họa; xác nhận cú pháp binding và supported compute trong workspace trước khi chạy thật.

## 3. Chia sẻ ra ngoài phải ghi rõ trust boundary

So sánh Databricks-to-Databricks sharing với open sharing theo identity người nhận, quy trình cấp/revoke, credential/token handling và loại asset. Ghi provider chịu trách nhiệm phần nào, recipient có thể đọc gì và ai xử lý credential. Đặt negative test: recipient thử mở object chưa được share phải bị từ chối.

Đừng sao chép dữ liệu nhạy cảm sang một catalog thứ hai nếu mục tiêu là chia sẻ có kiểm soát, trừ khi có yêu cầu rõ ràng cho bản sao. Nếu tạo materialization hoặc extract, bổ sung nó vào data map và retention plan; bản sao không tự được bao phủ bởi policy gắn ở bảng nguồn.

## 4. Điều tra bằng audit và lineage

Tình huống: `sales-refresh` đọc bảng `employee_payroll` rồi ghi kết quả vào `monthly_costs`. Phân tích audit event theo actor, action, object, timestamp, workspace, status và request context sẵn có. Dùng lineage để lần upstream/downstream, sau đó xác minh các node ở compute/path thực tế.

Truy vấn audit cần giới hạn khoảng thời gian, project đủ cột và principal có quyền đọc system table. Trước khi xuất kết quả, aggregate hoặc che identity nếu báo cáo không cần tên người. Lineage là bằng chứng quan hệ đã quan sát được trong phạm vi tính năng hỗ trợ; nó không chứng minh mọi export thủ công ngoài Databricks đều được ghi nhận.

Ghi vào incident record: query đã chạy, khoảng thời gian, nguồn dữ liệu, kết quả và điều chưa quan sát. Không đưa raw audit payload vào issue công khai.

## 5. Xây data map trước yêu cầu xóa

Giả định một người yêu cầu xóa `customer_id = C-104`. Lập hàng cho từng nơi lưu:

| Nơi chứa | Câu hỏi phải trả lời | Bằng chứng đóng việc |
|---|---|---|
| Bảng nguồn hiện tại | Có record active hoặc tombstone? | Query kiểm tra key/version và owner xác nhận |
| CDF / downstream tables | Có bản sao hoặc dữ liệu dẫn xuất? | Lineage + truy vấn theo key/token |
| Delta history/time travel | File cũ còn được giữ theo retention nào? | Table properties, history, kế hoạch vacuum |
| Deletion vectors/metadata-only delete | Cần purge/rewrite trước vacuum không? | Lệnh hoàn tất và kiểm tra file theo quy trình |
| Export/share/object storage | Có extract hoặc recipient bản ngoài? | Data contract, share inventory, recipient acknowledgement |
| Logs/backups | Có bản sao bị retention/legal hold chi phối? | Owner, retention window, ngoại lệ được phê duyệt |

Đặt trạng thái `logical delete complete` khác với `physical retention elapsed`. Nếu pháp lý yêu cầu lưu bản audit, không xóa log tùy tiện; ghi mục đích, quyền truy cập và kỳ hạn. Nếu có legal hold, escalates theo quy trình thay vì đánh dấu hoàn tất.

## 6. Delta retention và VACUUM

`DELETE` cập nhật trạng thái bảng; file dữ liệu cũ có thể vẫn tồn tại cho tới khi hết ngưỡng retention và thao tác `VACUUM` loại bỏ file không còn được transaction log tham chiếu. Sau đó, time travel về version cần các file đó không còn khả dụng. History log và data file có retention riêng; đừng chỉ kiểm `DESCRIBE HISTORY` để kết luận nội dung đã bị purge.

Khi deletion vectors đánh dấu dữ liệu bị xóa mà chưa rewrite file, xem hướng dẫn `REORG TABLE ... APPLY (PURGE)` và thời điểm chờ retention trước `VACUUM`. Không rút retention mặc định chỉ để đóng ticket nhanh: streaming lag, recovery, time travel, shallow clone và quy trình rollback có thể phụ thuộc vào dữ liệu cũ.

```text
delete/overwrite (logical state changes)
          ↓
check dependent tables, CDF, exports and holds
          ↓
purge/rewrite when applicable; wait for approved retention
          ↓
VACUUM within the approved scope
          ↓
verify expected history/time-travel boundary and downstream copies
          ↓
record evidence; keep legal/audit exceptions explicit
```

Sơ đồ là thứ tự review, không phải một lệnh tự động xóa toàn hệ thống.

## 7. Mini-project và tiêu chí nghiệm thu

Input giả: 8 row có hai region, hai mức sensitivity, một NULL; ba group, một service principal, hai workspace, một share recipient và một yêu cầu xóa. Nộp:

1. Ma trận principal × workspace × object × operation với expected allow/deny.
2. Ma trận row-filter/mask theo role, kể cả missing identity và NULL.
3. Data-flow map cho bảng nguồn, CDF, downstream, share, audit và retention.
4. 16 test với actual/expected, bao gồm object ngoài share và workspace không bound.
5. Deletion checklist phân biệt logical state, file purge, retention window, legal hold và external copies.

Đạt khi 16/16 kết quả theo oracle; salary không hiển thị ngoài HR; auditor không đọc row; recipient không truy cập object ngoài share; không ghi “đã xóa vật lý” khi chưa có bằng chứng tương ứng. Fixture kiểm logic dự kiến, không giả làm xác nhận Unity Catalog hoặc VACUUM trên workspace thật.

## Tài liệu chính thức

- [Unity Catalog volumes and privileges](https://docs.databricks.com/aws/en/volumes/privileges)
- [Workspace-catalog binding and securable objects](https://docs.databricks.com/aws/en/data-governance/unity-catalog/securable-objects)
- [Delta Sharing](https://docs.databricks.com/aws/en/opensharing)
- [Audit log system table](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- [Unity Catalog lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)
- [Remove unused files with VACUUM](https://docs.databricks.com/aws/en/delta/vacuum)
- [Table history and retention](https://docs.databricks.com/aws/en/tables/history)

## When not to use this approach

Do not claim subject erasure is complete from a successful DELETE alone. Inventory replicas, history, exports, downstream copies, retention rules, and any legal hold; involve the accountable data owner.
