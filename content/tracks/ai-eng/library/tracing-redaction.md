---
title: Tracing có ích và che dữ liệu trước khi ghi
summary: Dùng tracing khi một tác vụ gồm retrieval, model và tool nên một điểm latency tổng không đủ xác định lỗi.
  Trace nối các bước theo task; span ghi thời gian và trạng thái của một hoạt động. Không cần thu toàn raw prompt
  để có ích. Mục tiêu bài thực hành là tái dựng đường đi, biết bước nào chậm hoặc lỗi và kiểm rằng dữ liệu nhạy
  cảm không đi vào log hay export.
category: Công cụ
level: advanced
minutes: 10
order: 60
concepts:
- ai/llmops
- ai/llm-observability
tags:
- b6
---

# Tracing có ích và che dữ liệu trước khi ghi

Dùng tracing khi một tác vụ gồm retrieval, model và tool nên một điểm latency tổng không đủ xác định lỗi. Trace nối các bước theo task; span ghi thời gian và trạng thái của một hoạt động. Không cần thu toàn raw prompt để có ích. Mục tiêu bài thực hành là tái dựng đường đi, biết bước nào chậm hoặc lỗi và kiểm rằng dữ liệu nhạy cảm không đi vào log hay export.

## Hợp đồng trace tối thiểu
Ghi task_id, trace_id, span_id, parent, loại bước, thời gian bắt đầu/kết thúc, status và phiên bản cấu hình cần thiết. Usage và số lần thử phục vụ báo chi phí; source_id/version giúp tìm lỗi dữ liệu. Tránh ghi credential, body có PII hoặc kết quả SQL thô không cần thiết. Giới hạn độ dài field để một lỗi không làm log trở thành kho dữ liệu ngoài kiểm soát.

## Ví dụ đường đi
“Retrieval succeeded; generation timed out.” (Retrieval thành công; generation hết thời gian.) là chẩn đoán rõ hơn 'request fail'. Root span có hai span con: retrieve 40 ms và generate kết thúc timeout. Nếu retry model, ghi từng attempt dưới cùng task để tổng chi phí không bỏ sót. Một root span tồn tại không chứng minh trace đủ bước; phải so với hợp đồng pipeline của tác vụ đó.

## Che ở mọi đường ghi
Dùng một ranh giới serialize/redact trước khi gửi dữ liệu tới sink. Kiểm nested dict, exception message, tool result và export. Secret giả có thể xuất hiện trong traceback chứ không nằm ở field tên api_key. Giữ unit test chứa dữ liệu giả dễ nhận diện. Kiểm tệp export thực tế sau khi chạy, không chỉ đầu ra UI đã che. Cấp quyền đọc trace riêng và đặt retention theo mục đích debug.

## Độ phủ và mẫu số
Chạy 20 tác vụ gồm thành công, từ chối và lỗi. Yêu cầu 20/20 có span đúng đường đi, kể cả tác vụ không gọi tool hoặc dừng sớm theo thiết kế; expected spans phải ghi trước cho từng ca. Nếu 5 ca thiếu retrieval span khi lẽ ra phải có, báo độ phủ 15/20 thay vì loại chúng. Trace mất kết nối trong nhánh exception là lỗi observability cần sửa.

## Đọc latency
Đo duration từng span và toàn task. Call song song có thể có tổng duration lớn hơn wall time, nên không cộng mù để gọi đó là độ trễ người dùng. Báo p50/p95 cùng cỡ mẫu, concurrency, warmup và điều kiện cache. Một mẫu ba request không đủ đại diện p95 production. Dùng phép đo tải nhỏ để học cách ghi điều kiện chứ không đưa ra cam kết SLA từ demo.

## Trace JSON và thời gian thực tế
Ví dụ đã bỏ payload: {task_id: T001, trace_id: tr1, span_id: s2, parent: s1, kind: model, status: timeout, attempt: 1, duration_ms: 5000}. Retrieval span s3 cùng parent có duration 40 ms. Retry thêm span khác, không ghi đè s2 để che attempt thất bại. Nếu hai hoạt động song song, lấy root wall time từ mốc bắt đầu/kết thúc, không cộng duration một cách mù quáng. [Bài cache/cost](/library/ai-eng/cache-cost-worked-example) có năm số để tính p50/p95 và ghi rõ phương pháp phân vị.

## Khi nào KHÔNG nên dùng
Không bật ghi toàn bộ dữ liệu vĩnh viễn với lý do có thể cần debug. Không dùng trace để thay expected output hoặc oracle nghiệp vụ; trace cho biết đã chạy gì, không tự chứng minh đúng. Tái dùng [LLMOps](/library/ai-eng/llmops-evaluation-guardrails) và [PII](/library/ai-eng/pii-rights-bias) khi chọn dữ liệu quan sát.
