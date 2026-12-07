---
title: Quality gate cho AI enrichment trong pipeline
summary: Đo output AI so với baseline và giữ kiểm soát schema, căn cứ, sai lệch cùng chi phí.
category: Chiến lược
level: Professional B3
minutes: 13
order: 6
tags: [data-quality, ai-enrichment, evaluation, provenance]
concepts: [data/data-quality]
---

# Quality gate cho AI enrichment trong pipeline

## Xác định tác vụ trước khi gọi model

AI enrichment biến văn bản/dữ liệu thành nhãn, thuộc tính chuẩn hóa, trích xuất hoặc tóm tắt. Trước khi triển khai, ghi rõ trường nào được tạo, ai dùng, lỗi nào gây hại và có cần người duyệt không. Không gọi model chỉ vì pipeline có thể gọi API. Một baseline quy tắc hoặc giá trị “chưa biết” có thể an toàn và rẻ hơn.

## Tập đánh giá cố định

Tạo tập đại diện có nhãn chuẩn do người rà soát, tách theo loại ngôn ngữ, độ dài, thiếu dữ liệu và trường hợp dễ nhầm. Giữ record ID, phiên bản đầu vào, rubric/label, thời điểm duyệt và căn cứ. Không dùng dữ liệu đánh giá để tinh chỉnh prompt rồi báo kết quả như holdout độc lập.

So ít nhất hai phương án trên cùng tập:

| Chỉ số | Câu hỏi cần trả lời |
|---|---|
| Coverage | Bao nhiêu record có output dùng được? |
| Field validity | Kiểu, enum, required field có hợp lệ? |
| Accuracy/precision theo lớp | Lỗi tập trung ở nhãn hoặc nhóm nào? |
| Grounding | Output có trích được nguồn hỗ trợ không? |
| Review rate | Bao nhiêu record phải chuyển người duyệt? |
| Cost/latency | Mỗi 1.000 record tốn bao nhiêu và mất bao lâu? |

Accuracy tổng thể có thể che lớp hiếm. Báo confusion matrix hoặc precision/recall theo lớp khi chi phí false positive/negative khác nhau.

## Quality gate và lưu vết

Kiểm response schema trước khi publish. Parse error, thiếu căn cứ, output ngoài enum và timeout đi vào nhánh riêng có reason code; không âm thầm chuyển thành nhãn “unknown” nếu nghiệp vụ cần biết lỗi. Lưu model/prompt version, input reference, output, token/usage nếu có, latency và reviewer decision theo retention đã duyệt. Không lưu PII vào trace nếu không có nhu cầu/quyền phù hợp.

Gate có thể yêu cầu coverage ≥ 95%, schema validity 100%, recall lớp rủi ro ≥ ngưỡng được chủ sản phẩm chốt và review rate dưới giới hạn vận hành. Đây là ví dụ tiêu chí nội bộ, không phải ngưỡng phổ quát. Chọn ngưỡng từ rủi ro thực và giữ mẫu số rõ.

## Khi model hoặc prompt thay đổi

Chạy lại cùng eval set, so từng lát dữ liệu và kiểm regression. Không chỉ nhìn điểm judge tự động; LLM-as-judge có bias và có thể bỏ qua lỗi căn cứ. Duyệt thủ công mẫu lỗi/rủi ro cao. Nếu chất lượng giảm, giữ baseline, rollback prompt/model hoặc chuyển về review queue. Ghi run ID và phiên bản code để tái hiện.

## Khi nào không nên dùng

Không dùng output sinh làm ground truth để chấm chính nó. Không tự động ghi trường có ảnh hưởng quyền lợi cao nếu chưa có đánh giá rủi ro, human review và quy trình khiếu nại phù hợp. Fixture giả chỉ kiểm schema/orchestration; nó không chứng minh inference thật, chất lượng trên dân số thật hay chi phí production.

