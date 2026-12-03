---
title: 'Bậc 3 — Capture thật, replay có version và publish sau đối soát'
summary: Theo dấu ba thay đổi trên dữ liệu cũ, giữ tombstone để không resurrect và phát hiện mart dòng hàng đã stale.
category: Thực hành ingestion
level: intermediate
minutes: 18
order: 301
concepts: [data/cdc, data/idempotency, data/data-quality]
tags: [b3, cdc, replay, tombstone, backfill]
---
# Capture thật, replay có version và publish sau đối soát

## Tiếp tục hệ thống đã có

B1 có năm order; B2 dựng sáu dòng fact với paid 17000. B3 giữ lại mart đó làm
baseline, rồi thêm bảng nguồn có thể cập nhật và một mirror ở grain order. Cần
hiểu khóa, transaction, join, NULL và lỗi khác grain trước khi làm bài.

Lab dùng **trigger SQLite thật** để ghi change log trong cùng transaction với
nguồn. Nó không đọc PostgreSQL WAL, không chạy Debezium/Kafka và không được báo
là đã kiểm connector log-based. So sánh cơ chế này với [bài Debezium](/library/data-eng/cdc-with-debezium)
để tách điều đã thực thi khỏi kiến trúc cần môi trường khác.

## Ba thay đổi và con số phải đoán trước

`source_changes` làm một transaction: O004 từ pending thành paid (+3000), O001
tăng amount từ 10000 lên 11000 (+1000), rồi xóa O003 (-2000). Paid mới là
`17000 + 3000 + 1000 - 2000 = 19000`. Nguồn còn bốn order; mirror giữ bốn dòng
live và một tombstone.

Trigger sinh position 1, 2, 3 cho ba thao tác. Nếu rollback transaction nguồn,
change log cũng không còn những event đó. Đây là bằng chứng capture atomic của
lab, không phải bảo đảm mọi trigger được viết tùy ý đều đúng, hoặc mọi nguồn đều
cho phép thêm trigger. Ở production phải xét tải ghi, quản trị schema và retention.

## Tại sao MERGE theo key vẫn có thể sai?

Nếu nhận delete version 3 rồi xóa hẳn cả row và version, một create cũ version 1
đến sau có thể thấy “không tồn tại” và chèn record trở lại. Ngay cả khi record
đang tồn tại, delete cũ không được xóa một update mới hơn. Đó là lý do pattern
`WHEN MATCHED AND op='d' THEN DELETE` thiếu kiểm version có thể gây mất dữ liệu.

Mirror lab giữ khóa, source_seq và is_deleted sau delete, đồng thời bỏ các giá
trị payload không cần ở tombstone. Incoming version cũ hơn không ghi đè. Cùng
position/cùng payload được đếm là replay; cùng position/khác payload phải thất
bại. Đừng chỉ dùng `now()` hoặc thời điểm xử lý để chọn bản mới nhất.

SQL MERGE trong bài Debezium đã được chạy bằng DuckDB với stale delete, stale
create và hai event cùng log position nhưng khác source_order. Điều này kiểm
pattern SQL; chưa chứng minh cấu hình connector, Kafka ordering hoặc Iceberg
sink đó đã được chạy end-to-end.

## Checkpoint không được nhảy qua lỗ

Nếu chỉ nhận position 3, ghi checkpoint bằng MAX đã thấy sẽ bỏ qua 1 và 2 khi
đọc lại nguồn. Lab lưu received_positions và chỉ tiến committed_prefix khi mọi
position tiếp theo đã có. Nhận 3 trước giữ prefix 0; nhận 1 rồi 2 mới tiến tới 3.
Dữ liệu, dấu đã nhận và prefix commit trong cùng transaction.

Đây là một stream số nguyên liên tục do lab sở hữu. Kafka có offset theo
partition; LSN PostgreSQL không phải số đếm liên tục của một bảng và có thể gắn
nhiều event. Không chép thuật toán `prefix + 1` này vào connector khác mà bỏ qua
phạm vi, gap và metadata thứ tự của nguồn.

## Đối soát và phạm vi publish

`publish_range` lấy một transaction SQLite, đối chiếu từng khóa và các trường
business giữa source_orders với mirror live, rồi mới thay các partition ngày UTC
trong `[start, end)`. Chỉ so tổng tiền là chưa đủ: test đổi khóa O005 nhưng giữ
nguyên tổng paid 17000 vẫn phải làm quality gate thất bại.

Sau áp dụng đủ change, ngày 01/01 có 16000, ngày 02/01 có 3000. Backfill cùng
hai ngày hai lần phải có cùng kết quả và không xóa partition bên ngoài khoảng.
Nếu check thất bại, published_daily cũ giữ nguyên. Phạm vi atomic này chỉ đúng
cho các bảng cùng SQLite; object store và dịch vụ bên ngoài cần giao thức riêng.

## Mart B2 không tự được chữa

Mart dòng hàng cũ vẫn có paid 17000; mirror order mới có 19000. Chỉ biết tổng
O001 đổi thành 11000 chưa đủ biết dòng hàng nào tăng 1000. Không được tự chia
chênh lệch để làm test qua. `line_mart_is_current` phải trả false sau change;
muốn publish lại mart dòng hàng cần contract/feed correction của dòng hàng và
đối soát tương ứng. B3 chỉ công bố asset order-grain đã kiểm, không gọi mọi mart
của dự án là current.

## Chạy và nghiệm thu

Chạy `python content/tracks/data-eng/practice/b3_cdc.py` và `test_b3_cdc.py`.
Tám test method kiểm trigger rollback, prefix có lỗ, replay, tombstone, payload
xung đột, rollback sink, quality gate/backfill và mart B2 stale. Cố ý lỗi sau hai
event phải giữ cả mirror/progress như trước batch; retry sau đó đạt 19000.

Không dùng tombstone làm lý do giữ PII mãi mãi. Change log, raw và dedup state cần
retention, quyền và kế hoạch xóa riêng. Bậc governance sẽ áp chính sách đó; bỏ
version quá sớm cũng có thể mở lại rủi ro resurrect nên phải thiết kế cả vòng đời.
