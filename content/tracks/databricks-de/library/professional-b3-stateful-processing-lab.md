---
title: "CDC: version, event đến trễ và tombstone"
summary: Dùng event version và khóa idempotency để dựng latest state có thể phát lại mà không làm sống lại dữ liệu đã xóa.
category: Thực hành
level: Professional B3
minutes: 12
order: 2
tags: [cdc, replay, idempotency, tombstone]
concepts: [data/cdc, data/idempotency, data/scd-type-2]
---

# Xử lý trạng thái có phiên bản, event đến trễ và tombstone

## Khi nào dùng

Một luồng CDC có thể giao lại cùng event, giao event cũ sau event mới, hoặc gửi lệnh xóa. Nếu chỉ ghi đè theo thứ tự nhận, dữ liệu cũ có thể thắng dữ liệu mới; nếu xóa hẳn hàng khỏi bảng trạng thái, một bản cập nhật cũ đến trễ có thể tạo hàng đó trở lại. Bài này dựng mô hình tham chiếu để làm rõ các bất biến trước khi chọn cú pháp Databricks cụ thể.

## Ba khóa khác nhau

- **Event ID** nhận diện một thông điệp. Nó ngăn cùng thông điệp tạo hiệu ứng hai lần khi producer gửi lại.
- **Business key** nhận diện thực thể đang được chiếu trạng thái, ở đây là `order_id`.
- **Event version** quyết định thứ tự nghiệp vụ của các thay đổi cho cùng business key. Thời điểm nhận hoặc thứ tự file không thay cho version nếu event có thể đến trễ.

Ví dụ `M-001` cập nhật `O-001` lên version 2, rồi `M-003` mang version 1 mới đến. M-003 vẫn phải được lưu trong lịch sử đã xử lý để audit, nhưng không được thay trạng thái version 2. Quy tắc chiếu là chỉ cập nhật current state khi version mới lớn hơn version đang lưu.

## Tombstone thay vì mất dấu xóa

Event `DELETE` ở version 2 tạo tombstone cho `O-003`: giữ business key, version và dấu xóa trong trạng thái hiện tại. Truy vấn phục vụ người dùng lọc `is_deleted = false`; tiến trình đồng bộ vẫn nhìn thấy version xóa để từ chối event version 1 đến muộn. Tombstone không đồng nghĩa giữ dữ liệu cá nhân vô thời hạn: retention, nghĩa vụ xóa và lịch sử cần được thiết kế theo chính sách riêng.

## Replay phải có hai lớp bảo vệ

1. Đặt ràng buộc duy nhất trên `event_id` để lần phát lại không chèn event hai lần.
2. So `event_version` với current state theo business key; chỉ nhận version mới hơn.

Hai lớp giải quyết hai tình huống khác nhau. Cùng một event ID là bản giao lại; event ID khác nhưng version thấp hơn là event cũ chưa từng thấy. Nếu hệ thống chỉ có timestamp, cần xác định tính đơn điệu, độ phân giải, tie-breaker và xử lý timestamp lệch trước khi dùng nó làm thứ tự.

## Thực hành và giới hạn

Chạy `python` với script `check_b3_stateful_processing.py` trong thư mục `practice/`. Script đọc nguyên sáu event từ file `maintenance.jsonl` thuộc thư mục `fixtures/b2/changes/`, kiểm first pass và replay. Kết quả kỳ vọng: bốn key trong projection, version 2 thắng cho O-001/O-002, O-003 còn tombstone và lượt replay thứ hai không đổi trạng thái.

Đây là SQLite reference để kiểm bất biến và fixture, không chứng minh Delta `MERGE`, AUTO CDC hay Structured Streaming đạt đúng semantics. Trên Databricks, cần kiểm phiên bản/runtime, khóa sắp thứ tự và xử lý event trùng bằng tài liệu API hiện hành, rồi chạy test trên workspace được cấp quyền. Không lấy kết quả cục bộ này làm bằng chứng managed runtime.

## Khi nào không nên dùng

Không cần dựng latest-state projection nếu bài toán cần giữ mọi sự kiện bất biến để phân tích lịch sử; khi đó event log là dữ liệu chính và projection chỉ là một view dẫn xuất. Không dùng version theo từng thực thể nếu nguồn không cam kết thứ tự hoặc cho phép hai event cùng version mà không có quy tắc phân xử. Trước khi xóa tombstone, phải chứng minh cửa sổ nhận event cũ đã đóng theo hợp đồng nguồn và chính sách retention.

