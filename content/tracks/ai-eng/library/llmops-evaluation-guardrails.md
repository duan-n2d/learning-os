---
title: "LLMOps: đánh giá, quan sát và guardrails"
summary: "Cách đo chất lượng ứng dụng LLM trước và sau khi lên production: golden set, LLM-as-judge, tracing, ngân sách chi phí và guardrails."
category: "Vận hành"
level: "intermediate"
minutes: 9
order: 2
concepts: [ai/llmops]
tags: ["LLMOps", "evaluation", "guardrails", "observability"]
---

# LLMOps: đánh giá, quan sát và guardrails

Ứng dụng LLM không có "test pass/fail" quen thuộc: cùng một đầu vào có thể ra nhiều đầu ra hợp lệ. Nhưng điều đó không có nghĩa là không đo được. Nguyên tắc: **không thay đổi prompt, mô hình hay chunking mà không có số đo trước và sau**.

## 1. Offline evaluation

Chạy hệ thống trên một tập ví dụ cố định rồi chấm điểm, trước khi deploy.

**Golden set** là tập câu hỏi cùng đáp án hoặc tiêu chí đúng do con người xác nhận.
- Bắt đầu nhỏ: 30 đến 100 ví dụ thật còn hơn 1000 ví dụ tự sinh chưa kiểm.
- Lấy từ log thật (đã ẩn PII), bao gồm cả ca dễ, ca khó, câu hỏi ngoài phạm vi (hệ thống phải từ chối) và ca đối kháng.
- Gắn nhãn theo loại để biết điểm yếu nằm ở đâu.
- Version hoá như code; mỗi lần sửa lỗi production, thêm ca đó vào golden set (regression test).
- Giữ một phần làm held-out để không "học vẹt" golden set khi tinh chỉnh prompt.

**Đánh giá theo từng tầng** (đặc biệt với RAG), đừng chỉ chấm câu trả lời cuối:
- Retrieval: recall@k, MRR, đoạn đúng có nằm trong top-k không.
- Generation: câu trả lời có **faithful** (bám vào context) không, có trả lời đúng câu hỏi (relevance) không.
- Nhờ tách tầng, bạn biết lỗi do tìm sai hay do sinh sai.

**Loại chấm điểm**
- Deterministic: so khớp chính xác, regex, kiểm tra JSON schema, chạy SQL rồi so kết quả. Rẻ, ổn định, ưu tiên khi dùng được.
- Con người: chuẩn nhưng đắt; dùng để hiệu chuẩn các cách chấm khác.
- LLM-as-judge: mô hình khác chấm theo rubric, mở rộng được nhưng có bẫy (bên dưới).

## 2. LLM-as-judge: các bẫy thường gặp

Phương pháp này được nghiên cứu khá nhiều (ví dụ bài MT-Bench/Chatbot Arena, [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)), và các thiên lệch đã được ghi nhận:

- **Position bias**: khi so sánh A và B, judge có xu hướng thiên về vị trí nhất định. Cách giảm: chạy cả hai thứ tự rồi chỉ tính khi nhất quán.
- **Verbosity bias**: câu trả lời dài thường được chấm cao hơn. Đưa độ ngắn gọn vào rubric.
- **Self-preference**: mô hình có thể ưu ái đầu ra giống phong cách của chính nó. Dùng judge khác họ mô hình với hệ thống được chấm khi có thể.
- **Rubric mơ hồ**: "chấm 1 đến 10 độ tốt" cho kết quả nhiễu. Dùng tiêu chí nhị phân hoặc thang ngắn có mô tả từng mức, yêu cầu nêu lý do trước khi cho điểm.
- **Chưa hiệu chuẩn**: luôn so judge với nhãn người trên một mẫu (đo tỷ lệ đồng thuận) trước khi tin nó. Khi judge và người lệch nhau, sửa rubric, không sửa lời đồng thuận.
- Điểm số tuyệt đối ít ý nghĩa; so sánh tương đối giữa hai phiên bản trên cùng tập.

## 3. Online: tracing và observability

Offline không bắt hết được. Trên production cần quan sát từng request.

**Trace** của một request LLM nên ghi lại: input, các bước (retrieval, rerank, gọi tool, gọi mô hình), prompt đã ghép, output, độ trễ từng bước, số token vào/ra, chi phí ước tính, phiên bản prompt/mô hình, và định danh người dùng đã ẩn danh. Khái niệm trace/span là của observability nói chung (xem [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/)); nhiều công cụ LLM observability dựa trên cùng mô hình. Với dữ liệu nói chung xem thêm [Evaluation và observability](/library/data-eng/evaluation-and-observability).

Việc cần làm:
- Lấy mẫu trace để chấm tự động (judge) và người duyệt định kỳ.
- Thu **feedback người dùng** (like/dislike, sửa câu trả lời) và nối vào trace.
- Đưa các trace lỗi vào golden set.
- Cảnh báo theo: tỷ lệ lỗi, độ trễ p95, chi phí mỗi request, tỷ lệ từ chối, điểm faithfulness.
- Canary/A-B khi đổi prompt hoặc mô hình; có khả năng rollback nhanh.

## 4. Ngân sách chi phí và độ trễ

Đặt ngân sách trước khi tối ưu:

- **Chi phí** = token vào × giá vào + token ra × giá ra (giá hai chiều khác nhau, xem bảng giá hiện hành của nhà cung cấp). Theo dõi chi phí trên mỗi tác vụ thành công, không chỉ mỗi request.
- **Độ trễ**: time-to-first-token cho trải nghiệm streaming, và tổng thời gian cho tác vụ. Agent nhiều bước nhân độ trễ lên.
- Đòn bẩy: prompt ngắn gọn, giới hạn số đoạn retrieve, **prompt caching** khi nhà cung cấp hỗ trợ, mô hình nhỏ cho tác vụ dễ và mô hình lớn cho tác vụ khó (routing), cache kết quả cho câu hỏi lặp, batch API cho việc không cần tức thì, giới hạn `max_tokens` và số vòng lặp của agent.
- Luôn đo chất lượng sau mỗi lần cắt chi phí; giảm chi phí mà chất lượng tụt là nợ ẩn.

## 5. Guardrails

Guardrails là lớp kiểm soát quanh mô hình; không thay thế cho thiết kế hệ thống an toàn.

| Tầng | Ví dụ |
|---|---|
| Đầu vào | Giới hạn độ dài, phát hiện prompt injection, lọc/ẩn PII trước khi gửi ra ngoài, kiểm tra phạm vi chủ đề |
| Đầu ra | Validate JSON schema, kiểm tra citation có thật trong context, lọc nội dung độc hại, che PII |
| Hành động | Allowlist tool, quyền tối thiểu, xác nhận của người cho thao tác ghi/xoá/tiền, giới hạn tần suất, ngân sách bước |
| Dữ liệu | Phân quyền ở retrieval (chỉ lấy tài liệu người dùng được xem), xem [Access control](/library/data-eng/access-control-rbac-rls-cls) |

Điểm cần nhớ:
- **Prompt injection** (trực tiếp hoặc gián tiếp qua tài liệu/web được lấy về) là rủi ro được OWASP liệt kê trong [Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/). Không thể ngăn hoàn toàn bằng prompt; hãy giới hạn hậu quả: quyền hạn thấp, dữ liệu nhạy cảm tách khỏi tool có khả năng gửi ra ngoài, người duyệt cho hành động rủi ro.
- Guardrail cũng có false positive; đo cả tỷ lệ chặn nhầm.
- Kiểm thử bằng bộ ca red-team và đưa vào golden set.

## Vòng lặp vận hành

1. Golden set + metric theo tầng.
2. Thay đổi → chạy offline → so với baseline.
3. Deploy dần (canary), có tracing và cảnh báo.
4. Ca lỗi thật → vào golden set.
5. Xem lại chi phí, độ trễ và chất lượng hằng tuần.

Một đội làm đều vòng lặp này sẽ vượt đội có mô hình "xịn hơn" nhưng không đo gì.
