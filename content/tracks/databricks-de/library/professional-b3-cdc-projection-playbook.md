---
title: "CDC: chuẩn hóa version, MERGE và projection"
summary: Chọn một thay đổi xác định cho mỗi khóa, giữ lịch sử event và cập nhật projection an toàn khi nguồn đến trễ.
category: Chiến lược
level: Professional B3
minutes: 14
order: 4
tags: [cdc, merge, versioning, idempotency]
concepts: [data/cdc, data/idempotency, data/scd-type-2]
---

# CDC: chuẩn hóa version, MERGE và projection

## Tách event log khỏi bảng phục vụ truy vấn

CDC cung cấp thay đổi. Event log giữ thông điệp nguồn theo thứ tự/version và phục vụ audit; current-state projection trả lời trạng thái mới nhất; SCD Type 2 trả lời trạng thái tại từng khoảng hiệu lực. Đây là ba sản phẩm khác nhau, có thể cùng tồn tại. Không dùng một bảng “latest row” để thay cho yêu cầu lịch sử.

Mỗi event tối thiểu cần event ID ổn định, business key, version hoặc sequence có thứ tự, operation, event time và payload. Nguồn phải quy định version tăng như thế nào, có thể bị trùng/tie không, và cách sửa event đã phát. Timestamp không đủ nếu độ phân giải gây tie hoặc đồng hồ nguồn không đáng tin.

## Khử mơ hồ trước khi MERGE

Nếu nhiều source row cùng business key chạm cùng target row, trước hết chọn một record winner theo quy tắc xác định. Ví dụ: lớn nhất theo `(source_version, source_sequence, event_id)`, trong đó từng thành phần có thứ tự rõ. `dropDuplicates(key)` không đồng nghĩa “lấy bản mới nhất”. Kiểm tra uniqueness sau chuẩn hóa và phát lỗi nếu tie không có tie-breaker, thay vì chọn ngẫu nhiên.

Pseudocode:

```text
source_unique = latest_by(key, version, sequence, stable_event_id)
assert one_row_per(source_unique, key)
merge source_unique into current_state
    only when source.version > target.version
```

Mệnh đề so version bảo vệ khi một event cũ đến sau event mới. Ledger theo event ID chặn bản giao lại. Hai kiểm tra giải quyết hai trường hợp riêng; cần cả hai khi nguồn có thể retry và phát trễ.

## Xử lý delete và lịch sử

Delete trong current-state nên để lại tombstone gồm key, version và dấu xóa. Query người dùng lọc tombstone; consumer replay vẫn thấy version cao để từ chối event cũ. Đối với SCD2, delete thường đóng khoảng hiệu lực hiện tại và có thể tạo trạng thái đã xóa theo quy tắc sản phẩm. Phải đặc tả `valid_from`, `valid_to`, current flag và hành vi khi update đến muộn.

Tombstone là dấu kiểm soát, không phải lý do giữ thông tin cá nhân vô thời hạn. Tách payload nhạy cảm khỏi khóa/version tối thiểu nếu chính sách yêu cầu xóa; kiểm tra bản sao, log, retention và quyền truy cập.

## Replay và đối soát

Chạy test cùng batch hai lần: lần đầu lưu event và cập nhật đúng projection; lần hai không thêm event hoặc đổi output. Sau đó chạy các thứ tự giao event khác nhau và xác nhận state cuối vẫn giống nhau. Đếm rõ accepted, stale, duplicate ID, invalid và delete. Nếu chỉ so trạng thái cuối, lỗi mất lịch sử hoặc xử lý trùng vẫn có thể bị che khuất.

## Khi nào không nên dùng

Không ép current state nếu yêu cầu phân tích cần từng event. Không bật xử lý CDC managed trước khi xác minh runtime/API, schema evolution, khóa và semantics delete đang hỗ trợ. SQLite fixture kiểm bất biến thuật toán; nó không nghiệm thu Delta `MERGE`, AUTO CDC hay behavior của một Databricks Runtime cụ thể.

