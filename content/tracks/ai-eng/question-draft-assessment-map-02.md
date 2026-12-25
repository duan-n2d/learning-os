# Đề xuất assessment-map phiên bản 02: 35 nháp

[Map JSON hiện hành](question-draft-assessment-map-02.json) gồm 29 hàng cũ và 6 hàng mới. Bản [29 hàng](question-draft-assessment-map.json), báo cáo và receipt của nó được giữ nguyên theo phiên bản source lúc lập; không cập nhật hash cũ để giả đã kiểm bài sau sửa. Map 02 lấy hash bài hiện hành và giữ nguyên vị trí 29 hàng trước, thêm sáu vị trí dưới đây.

| Câu thêm | Lesson cần học trước | Phần đọc/giao thực hành | Checkpoint sớm nhất |
|---|---|---|---|
| llm-basics #29 | llm-eval-baseline | Structured contracts: coverage/accuracy-answered, hai cổng, zero answers; lưu bảng policy và mẫu số | llm-apps-checkpoint |
| llm-basics #40 | llm-prompt-structured, validation-and-abstention | Structured contracts: raw JSON → pairs → dict, policy duplicate key theo object, rồi schema | llm-apps-checkpoint |
| llm-basics #30 | sdk-client, llm-prompt-structured | Structured contracts: byte stream và decoder state; phân biệt với SDK đã trả text/event | llm-apps-checkpoint |
| llm-basics #36 | pydantic-preparation, validation-and-abstention | Ticket schema: batch/error loc, index 0-based và log field/type có chọn lọc | llm-apps-checkpoint |
| foundations #20 | python-data, git-env-secrets | Python mục 0: environment cho process con; kiểm thiếu key/mode bằng secret giả | python-api-checkpoint |
| foundations #47 | baseline-metrics, leakage-overfitting, evaluation-protocol | Baseline: manifest nhãn và chấm output cố định trước/sau sửa evaluator | ml-evaluation-checkpoint |

Các phần thêm đã có ví dụ/code kiểm theo [review prerequisite](cross-bank-prerequisite-review-01.md); không coi một lần mở bài là đã làm được. Bài dài chia việc đọc/thực hành qua các lesson đã nêu, không yêu cầu đọc toàn bài 35 phút trong một focus session. Bốn câu LLM mới không đưa vào checkpoint LLM foundations trước các lesson ứng dụng. Ba câu graph từ bản trước vẫn tùy chọn và không tính qua bậc bắt buộc.

Đây là **proposal 35 hàng, không phải map toàn bộ 350 câu**. Tất cả stem/ID đề xuất chưa được duyệt/áp dụng. App vẫn chỉ lọc domain, chưa cưỡng chế chapter/prerequisite. Đề xuất registry server trong báo cáo map 01 vẫn chưa triển khai: chỉ nhận ID được phép cho checkpoint, từ chối checkpoint/track không khớp, không bù bằng câu tương lai/graph và giữ lịch sử bài thi cũ. Chưa thêm field YAML, đổi API hoặc sửa code ứng dụng.

Đối chiếu phiên bản này kiểm đủ 35 old/proposed ID với receipt gốc, lesson tồn tại và đứng trước checkpoint, domain khớp, source hash và ba hàng optional. Các kiểm tra cấu trúc đó không chứng minh độ phân biệt, cân bằng difficulty, người học đã thành thạo hoặc toàn bộ semantic pairs đã hết trùng.
