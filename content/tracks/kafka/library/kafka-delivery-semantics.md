---
title: Delivery semantics và idempotency trong Kafka
summary: Chọn at-most-once, at-least-once hay exactly-once bằng cách nhìn vào thứ tự commit offset, side effect và khả năng khôi phục của sink.
category: Data engineering
level: intermediate
minutes: 9
order: 2
concepts: [data/kafka, data/exactly-once, data/idempotency]
tags: [Kafka, delivery semantics, idempotency, reliability]
---

# Delivery semantics và idempotency trong Kafka

Khi một consumer đọc message, xử lý nó và ghi kết quả ra hệ thống khác, luôn có một khoảng thời gian giữa các bước. Nếu process chết trong khoảng đó, hệ thống phải quyết định: chấp nhận mất dữ liệu, chấp nhận xử lý lại, hay phối hợp transaction để kết quả logic chỉ xuất hiện một lần. Đây là bài toán delivery semantics.

## Ba mô hình cơ bản

**At-most-once** commit offset trước khi xử lý hoặc bỏ qua lỗi. Một message có thể bị mất nhưng không bị xử lý hai lần. Mô hình này chỉ phù hợp khi dữ liệu có thể tái tạo, mất một vài event không đáng kể, hoặc latency quan trọng hơn độ đầy đủ.

**At-least-once** xử lý và ghi kết quả trước, sau đó mới commit offset. Nếu process chết sau khi ghi nhưng trước khi commit, message sẽ được đọc lại. Đây thường là lựa chọn thực tế cho data pipeline vì có thể thiết kế sink idempotent và không âm thầm mất dữ liệu.

**Exactly-once** phối hợp việc đọc, xử lý và ghi trong cùng phạm vi transaction được hỗ trợ. Kafka transactions có thể giúp với các thao tác Kafka-to-Kafka, nhưng không tự mở rộng transaction sang một API, database hoặc object storage bất kỳ. Vì vậy “exactly-once end-to-end” phải được chứng minh theo từng boundary, không nên chỉ bật một config rồi tuyên bố.

## Vì sao commit offset không đủ?

Giả sử consumer nhận event `order_id=42`, ghi một dòng vào warehouse, rồi process bị kill trước khi commit offset. Khi khởi động lại, Kafka giao lại event. Nếu sink chỉ `INSERT`, doanh thu có thể bị đếm hai lần. Nếu consumer commit trước khi ghi warehouse, tình huống ngược lại xảy ra: process chết sau commit và trước khi ghi, event bị bỏ qua.

Giải pháp thường dùng là chấp nhận at-least-once ở biên Kafka và làm cho side effect có thể lặp an toàn:

- Gán `event_id` ổn định cho mỗi event.
- Đặt unique key hoặc dùng `MERGE`/upsert theo `event_id` hoặc business key + version.
- Lưu source position như topic, partition, offset hoặc CDC LSN để audit.
- Chỉ commit offset sau khi sink xác nhận thành công.
- Đưa message lỗi lâu dài vào DLQ cùng payload, metadata và nguyên nhân lỗi.

Idempotency không có nghĩa là bỏ qua mọi bản ghi trùng. Hai event khác nhau của cùng `order_id` có thể là hai trạng thái hợp lệ. Cần phân biệt duplicate của cùng event với update mới hơn bằng `event_id`, version, `updated_at` hoặc source sequence.

## Cách chọn cho một pipeline

Trước hết hãy vẽ các bước và failure boundary: đọc Kafka, deserialize, validate, transform, ghi sink, commit offset. Với mỗi boundary, trả lời ba câu hỏi: nếu crash ở đây thì mất dữ liệu hay duplicate? Có thể retry không? Có cách reconciliation để phát hiện lệch không?

Một pipeline tốt không chỉ có cấu hình retry. Nó còn có metric consumer lag, số lần retry, DLQ rate, số record đã xử lý và đối soát source-to-sink. Khi replay, nên ghi vào output tạm hoặc chạy theo partition/time range có kiểm soát trước khi merge vào bảng production.

Cuối cùng, hãy ghi rõ guarantee trong tài liệu của pipeline. “At-least-once với idempotent sink theo event_id” là một cam kết có thể kiểm thử. “Exactly-once end-to-end” mà không nêu transaction boundary thường chỉ là khẩu hiệu.
