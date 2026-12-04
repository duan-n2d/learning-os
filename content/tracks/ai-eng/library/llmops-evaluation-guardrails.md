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

Ứng dụng LLM có phần kiểm pass/fail xác định như schema/quyền và phần đầu ra ngôn ngữ cần rubric vì một input có thể có nhiều đáp án hợp lệ. Nguyên tắc: **không thay đổi prompt, mô hình hay chunking mà không có số đo trước và sau**.

## 1. Offline evaluation

Chạy hệ thống trên một tập ví dụ cố định rồi chấm điểm, trước khi deploy.

**Golden set** là tập câu hỏi cùng đáp án hoặc tiêu chí đúng do con người xác nhận.
- Bắt đầu với tập nhỏ đã kiểm nhãn và độ phủ, ví dụ30–100 ca phù hợp mục tiêu; ghi nguồn gốc thật/giả thay vì mặc định dữ liệu thật luôn tốt hơn synthetic.
- Nếu dùng log thật, kiểm quyền/mục đích và giảm/che PII theo policy; bao gồm ca dễ, ca khó, ngoài phạm vi và đối kháng. Dữ liệu giả đã kiểm vẫn là mặc định khi học.
- Gắn nhãn theo loại để biết điểm yếu nằm ở đâu.
- Version hoá như code; khi sửa lỗi production, thêm ca phù hợp vào regression development. Không tự đổi tập held-out đã khóa rồi dùng lại nó để chọn prompt.
- Giữ một phần làm held-out để không "học vẹt" golden set khi tinh chỉnh prompt.

**Đánh giá theo từng tầng** (đặc biệt với RAG), đừng chỉ chấm câu trả lời cuối:
- Retrieval: recall@k, MRR, đoạn đúng có nằm trong top-k không.
- Generation: câu trả lời có **faithful** (bám vào context) không, có trả lời đúng câu hỏi (relevance) không.
- Nhờ tách tầng, bạn biết lỗi do tìm sai hay do sinh sai.

**Loại chấm điểm**
- Deterministic: so khớp chính xác, regex, kiểm tra JSON schema, chạy SQL rồi so kết quả. Rẻ, ổn định, ưu tiên khi dùng được.
- Con người: chấm theo rubric, kiểm bất đồng và lỗi nhãn; dùng để hiệu chuẩn các cách chấm khác, không giả định người chấm luôn đúng.
- LLM-as-judge: mô hình khác chấm theo rubric, mở rộng được nhưng có bẫy (bên dưới).

## 2. LLM-as-judge: các bẫy thường gặp

Phương pháp này được nghiên cứu khá nhiều (ví dụ bài MT-Bench/Chatbot Arena, [arXiv 2306.05685](https://arxiv.org/abs/2306.05685)), và các thiên lệch đã được ghi nhận:

- **Position bias**: khi so sánh A và B, judge có thể lệch theo vị trí. Chạy cả hai thứ tự, giữ ca không nhất quán và báo mẫu số/quy tắc bất định đã chốt; không loại ca sau khi thấy điểm để làm đẹp score.
- **Verbosity bias**: judge có thể thưởng câu dài dù không thêm bằng chứng. Chấm độ dài theo yêu cầu tác vụ, không mặc định càng dài hoặc càng ngắn càng tốt.
- **Self-preference**: mô hình có thể ưu ái đầu ra giống phong cách của chính nó. Dùng judge khác họ mô hình với hệ thống được chấm khi có thể.
- **Rubric mơ hồ**: "chấm 1 đến 10 độ tốt" có thể cho kết quả nhiễu. Dùng tiêu chí nhị phân hoặc thang ngắn có mô tả từng mức, kèm ID bằng chứng/nhận xét ngắn khi cần; không yêu cầu lưu lập luận nội bộ đầy đủ.
- **Chưa hiệu chuẩn**: so judge với nhãn người trên một mẫu trước dùng rộng. Đọc bất đồng; nếu rubric/nhãn nguồn sai thì sửa có version và lý do, không ép nhãn người chạy theo judge chỉ để tăng agreement.
- Điểm tuyệt đối cần rubric/mẫu số rõ để dùng làm gate; so cặp giữa hai phiên bản trên cùng tập trả lời một câu hỏi khác. Không đổi accuracy thành score thắng/hòa/thua mà giữ nguyên tên metric.

## 3. Online: tracing và observability

Xem [tracing](/library/ai-eng/tracing-redaction): task/span, trạng thái, usage, độ phủ và che dữ liệu trước export.

## 4. Ngân sách chi phí và độ trễ

Xem [release và serving](/library/ai-eng/release-and-serving): đo workload cố định, p50/p95 và chi phí mỗi tác vụ thành công, tính cả retry.

## 5. Guardrails

Xem [ranh giới thực thi](/library/ai-eng/injection-boundaries): quyền backend, kiểm input, egress và safety gate không được bù bằng điểm trung bình.

## Vòng lặp vận hành

1. Golden set + metric theo tầng.
2. Thay đổi → chạy offline → so với baseline.
3. Deploy dần (canary), có tracing và cảnh báo.
4. Ca lỗi thật → vào golden set.
5. Xem lại chi phí, độ trễ và chất lượng hằng tuần.

Vòng lặp này giúp phát hiện regression và đọc tradeoff giữa chất lượng, chi phí, độ trễ; nó không bảo đảm một đội hoặc mô hình luôn tốt hơn.


## Ba tiêu chí không thay thế nhau

Retrieval cố gắng tìm nguồn phù hợp, không bảo đảm luôn lấy đúng. Faithfulness kiểm khẳng định có được context hỗ trợ; unsupported chưa chắc sai thực tế. Correctness so với nguồn/đáp án chuẩn đã kiểm; context sai vẫn có thể tạo câu faithful nhưng incorrect. Answer relevance kiểm có giải quyết câu hỏi; bám nguồn nhưng lạc đề vẫn relevance thấp.

## Một phép hiệu chuẩn nhỏ
Dùng [rubric có nhãn mẫu](/library/ai-eng/evaluation-rubric-lab): correctness, support và relevance có thể khác nhau trên cùng câu trả lời. Với sáu nhãn người và sáu nhãn judge minh họa, bốn ca đồng thuận cho agreement 4/6. Đọc hai bất đồng, kiểm rubric và nguồn trước khi mở rộng. Không loại ca đổi thứ tự A/B làm judge đổi ý khỏi báo cáo; giữ chúng như tín hiệu bất định. Dùng tập hiệu chuẩn riêng với tập đánh giá phiên bản để tránh chọn judge chỉ vì cho điểm đẹp.

## Khi nào KHÔNG nên dùng

Không dùng judge tự động làm oracle duy nhất hoặc lấy điểm trung bình bù lỗi quyền. Với demo nhỏ, bắt đầu bằng rubric và nhãn người chấm trước khi thêm hạ tầng quan sát phức tạp.
