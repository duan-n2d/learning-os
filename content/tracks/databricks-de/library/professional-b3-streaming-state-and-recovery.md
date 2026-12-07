---
title: Streaming state, watermark và phục hồi checkpoint
summary: Quyết định event nào còn được chấp nhận, state nào có thể dọn và cách khôi phục query có kiểm soát.
category: Chiến lược
level: Professional B3
minutes: 14
order: 5
tags: [structured-streaming, watermark, checkpoint, replay]
concepts: [data/streaming, data/idempotency]
---

# Streaming state, watermark và phục hồi checkpoint

## Ba mốc thời gian

**Event time** là lúc sự kiện xảy ra theo nguồn. **Processing time** là lúc hệ thống xử lý. **Watermark** là ranh giới tiến triển mà engine dùng để giới hạn dữ liệu đến trễ và dọn state trong phép toán có trạng thái. Watermark là thỏa thuận vận hành cho một luồng, không phải lời hứa mọi event cũ hơn sẽ được giữ hoặc mọi event mới hơn chắc chắn hợp lệ trong mọi sink.

Vẽ timeline trước khi chọn cấu hình: window 10:00–10:05, event xảy ra 10:04 nhưng đến 10:17, watermark đã tiến qua mốc nào? Câu trả lời phụ thuộc watermark và trigger/input progress. Kiểm event ngay trước, ngay tại và ngay sau biên; xác định sink có update kết quả cũ hay bỏ event.

## State cần có giới hạn

Aggregation/window/join có thể giữ state theo key. Nếu không có điều kiện dọn phù hợp, state tăng theo thời gian và làm tăng tài nguyên. Watermark giúp giới hạn một số stateful operation dựa trên event time, nhưng không thay thế kiểm skew, cardinality, state size hoặc retention nghiệp vụ. Theo dõi input rate, processed rate, state rows/bytes, batch duration và phần dữ liệu trễ bị loại nếu runtime cung cấp các metric đó.

## Checkpoint thuộc về một query identity

Checkpoint giữ tiến độ và state cần để tiếp tục. Xác định owner, source, sink, checkpoint path, schema/state shape và query identity. Không cho hai bản query cùng ghi một sink/checkpoint nếu không có cơ chế ownership rõ. Thay đổi stateful operator, schema hoặc source cần đánh giá tương thích; xóa checkpoint để “sửa lỗi” có thể gây đọc lại toàn bộ, mất state hoặc ghi lặp.

Runbook nên phân biệt:

1. **Restart cùng logic và checkpoint:** tiếp tục từ tiến độ đã lưu.
2. **Repair logic tương thích:** dùng phương án update/restart được runtime hỗ trợ và so output.
3. **Reset có chủ ý:** lưu trạng thái cũ, chốt input range, dự đoán replay, chọn checkpoint mới và có đối soát downstream.

## Kiểm thử có oracle

Dùng fixture nhỏ gồm event đúng thứ tự, event trễ, duplicate, key skew và khoảng thời gian trống. Đóng băng expected output theo event-time window. Chạy lại cùng input; kiểm count, version, state size nếu có và kết quả sink. Fault injection sau khi sink commit nhưng trước khi orchestration ghi nhận thành công giúp phát hiện side effect không idempotent.

## Khi nào không nên dùng

Không dùng watermark để thay chính sách lưu lịch sử hoặc để loại dữ liệu trễ mà chưa thống nhất với chủ dữ liệu. Không reset checkpoint như cách retry thông thường. Bài lab local có thể mô phỏng event/version nhưng không chứng minh checkpoint semantics trên Databricks; cần test workspace với runtime, quyền, source/sink và run ID thực.

Tài liệu: [Structured Streaming checkpoints và khả năng tương thích khi thay query](https://docs.databricks.com/aws/en/structured-streaming/checkpoints).

