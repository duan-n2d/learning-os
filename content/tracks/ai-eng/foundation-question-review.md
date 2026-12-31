# Review ngân hàng nền tảng AI — 50 câu B1

Đã đọc riêng stem, bốn lựa chọn, đáp án và lời giải của đủ 50 câu trong foundations. Đây là lô đầu của phần rà toàn ngân hàng 350 câu, không thay kết quả review bài giảng thành nghiệm thu câu hỏi/thẻ.

## Sửa đã áp dụng

- Đổi thứ tự lựa chọn và cập nhật chỉ mục đáp án tương ứng; giữ nguyên mọi lựa chọn và nội dung đáp án đúng. Giữ type, difficulty, stem, thứ tự câu và ID. Nguồn cũ có chu kỳ đáp án 0–1–2–3 đúng cả 50 câu; sau sửa, đoán theo chu kỳ cũ chỉ đúng 7/50. Phân bổ vị trí vẫn 13/13/12/12. Đây là bỏ một mẫu đoán, không phải hiệu chỉnh độ khó hay làm ngân hàng không thể đoán.
- Làm rõ 17 lời giải: POST không luôn tạo mới; DictReader không tự validate; biến môi trường không tự bảo vệ secret; read timeout khác deadline tổng; idempotency có hợp đồng/phạm vi; fixture và dependency pin có giới hạn; ID normalization cần hợp đồng; metric có mẫu số0; grouping không chặn mọi leakage; scaler cần fit trong train fold; success toàn tác vụ và chất lượng có điều kiện phải có mẫu số riêng.
- Không đụng 23 trường hợp thẻ cũ; các deck, bảy bank còn lại, learn, library và path giữ hash đầu lô. Không thay hoặc xóa câu, không tự duyệt stem mới.

## Nhận xét từng câu

| Câu | Nhận xét | Trường thay đổi |
|---|---|---|
| Q1 | GET safe semantics, phân biệt yêu cầu của client với access logging và POST theo hợp đồng. | options, answer, explanation |
| Q2 | 401 kiểm credential; không biến lỗi này thành yêu cầu chỉnh retrieval. | options, answer |
| Q3 | 429 là rate limit, không chứng minh API key hết hạn. | options, answer |
| Q4 | HTTP success không xác nhận schema nghiệp vụ. | options, answer |
| Q5 | Phân biệt JSON null với Python None và JavaScript undefined. | options, answer |
| Q6 | DictReader dùng header/fieldnames; dict chưa là dữ liệu đã validate. | explanation |
| Q7 | Content-Type mô tả media type, không là quyền hay chứng cứ schema đúng. | options, answer |
| Q8 | venv tách dependency; không gọi nó là security sandbox. | options, answer |
| Q9 | Biến môi trường phù hợp ví dụ; thêm giới hạn chống lộ secret. | options, answer, explanation |
| Q10 | Read timeout có hợp đồng riêng, khác deadline toàn tác vụ. | options, answer, explanation |
| Q11 | Connection timeout chỉ giới hạn thiết lập kết nối theo client. | options, answer |
| Q12 | Jitter giảm retry đồng bộ; không làm request tự hợp lệ. | options, answer |
| Q13 | Idempotency key cần endpoint, phạm vi và thời hạn hỗ trợ. | options, answer, explanation |
| Q14 | Parse cú pháp khác validate hợp đồng; các trường hợp có thể cùng thất bại. | options |
| Q15 | Fixture parser có oracle; phân biệt với định nghĩa fixture rộng hơn. | options, answer, explanation |
| Q16 | 0012 và 12 có thể là hai ID; không ép số máy móc. | options, answer |
| Q17 | Pagination cần đi tiếp theo hợp đồng, không suy page đầu là đủ. | options |
| Q18 | Dependency pin không cố định model API hoặc toàn môi trường. | options, answer, explanation |
| Q19 | Normalization phải được cho phép bởi hợp đồng ID và kiểm va chạm. | options, explanation |
| Q20 | Redaction trước log/export, không chỉ che ở UI cuối. | options, answer |
| Q21 | Validation chọn cấu hình; test đã dùng để chọn không còn giữ riêng. | options, answer |
| Q22 | Baseline đơn giản làm mốc; không cherry-pick test. | options, answer |
| Q23 | Xác định urgent là lớp dương để gọi bỏ sót là FN. | options, answer |
| Q24 | Báo urgent trên normal là FP; đối chiếu với FN ở câu trước. | options, answer |
| Q25 | Precision dùng predicted positives, cần chính sách khi mẫu số 0. | options, answer, explanation |
| Q26 | Recall dùng actual positives, cần chính sách khi không có ca dương. | options, answer, explanation |
| Q27 | TP6/FP2 cho precision0.75; không suy recall khi thiếu FN. | options, answer, explanation |
| Q28 | TP6/FN4 cho recall0.6; không dùng FP làm mẫu số. | options, answer |
| Q29 | P=R=0.8 cho F1=0.8, không cộng hay nhân hai tỷ lệ. | options, answer |
| Q30 | Majority baseline có thể 99% accuracy nhưng bỏ mọi urgent. | options, answer |
| Q31 | Customer grouping chặn cùng khách qua hai tập, không chặn mọi leakage. | options, answer, explanation |
| Q32 | Thông tin chỉ có sau đóng ticket không dùng dự đoán lúc mở. | options |
| Q33 | Train/validation gap là dấu hiệu cần chẩn đoán, không kết luận chỉ từ HTTP. | options |
| Q34 | Confusion matrix ghi phân loại thật/dự đoán, không là latency chart. | options, answer |
| Q35 | Timeout giữ trong success-rate denominator đã định; metric điều kiện phải ghi riêng. | options, answer, explanation |
| Q36 | Kết quả chưa rõ sau timeout cần kiểm trạng thái và cùng khóa được hỗ trợ. | options, answer |
| Q37 | Lỗi credential lặp không giải bằng retry vô hạn. | options, answer |
| Q38 | Version mới cần quy tắc tường minh, không đồng nhất thứ tự nhận với freshness. | options, answer |
| Q39 | Giữ dạng chuỗi và raw ID; các thực thể 0012/12 không được gộp. | options, answer |
| Q40 | HTML dưới status200 là lỗi hợp đồng JSON, không đếm thành công. | options |
| Q41 | Retry đồng bộ cần jitter/budget; số client không thay nguyên lý. | options, answer |
| Q42 | Mock kiểm nhánh kỹ thuật, không đo model quality của lời gọi thật. | options, answer |
| Q43 | Ticket revisions cần grouping; khác khách mới hoặc time split. | options, answer, explanation |
| Q44 | Test bị nhìn nhiều lần phải coi là dữ liệu điều chỉnh, không chỉ đổi tên. | options, answer |
| Q45 | Ưu tiên urgent recall cùng giới hạn false positives theo chi phí lỗi. | options, answer |
| Q46 | Scaler fit trong train hoặc train fold, không fit test. | options, answer, explanation |
| Q47 | F1 gap cần kiểm dữ liệu/nhãn/split trước khi tăng model size. | options, answer |
| Q48 | 18/25 là toàn tác vụ, 18/20 chỉ trên ca trả lời; ghi cả timeout. | options, answer, explanation |
| Q49 | Grouped CV kiểm khách chưa thấy; số nhóm/folds và phân bố phải hợp lệ. | options, answer, explanation |
| Q50 | Bất đồng nhãn cần rubric/adjudication, không xóa ca khó cho đẹp điểm. | options, answer |

## Trùng ý còn mở

Ít nhất ba cặp ứng viên vẫn cần đề thay khác kỹ năng và duyệt trước khi đổi stem/ID: **Q4/Q40, Q12/Q41, Q16/Q39**. Giữ câu đầu làm mốc trong đề xuất; chưa áp dụng thay thế. Bảng ID/stem và lý do ở [semantic-candidates.json](practice/runtime-evidence/foundation-question-review/semantic-candidates.json). Việc đổi vị trí lựa chọn không xử lý trùng ý.

Các nhóm precision/recall→tính số và grouping→cross-validation được đọc theo thao tác cần làm, không chỉ so từ giống nhau; vẫn cần đối chiếu với bảy bank còn lại trước kết luận toàn track. Chưa kiểm ngữ nghĩa toàn bộ 324 thẻ; không gọi track đã hết trùng.

## Kiểm chứng

Worker grade thực được trích từ source và chạy trong Node24: 50 câu ×7 response gồm cả bốn lựa chọn, null, ngoài miền và string thay số =350 lượt; mỗi câu chỉ nhận đúng một lựa chọn số. Đây là kiểm hàm thật trong VM, chưa chạy endpoint/D1.

React Exam thực kiểm đủ 50 câu ở desktop/mobile/dark, tổng150 lượt chọn và xem feedback. API check được chặn và trả từ kết quả worker-core riêng, không viết DB hoặc gọi model. Đối chiếu stem/lời giải với nguồn, không tràn ngang hoặc lỗi JavaScript. Không dùng kiểm render làm bằng chứng kiến thức hoặc độ khó đã được hiệu chỉnh.

validate/content:check đều exit0. So đủ350 ID câu hiện hành với baseline đầu lô:0 đổi; mọi file nguồn ngoài foundations giữ hash. Snapshot cũ, before/after từng trường và logs nằm ở [review](practice/runtime-evidence/foundation-question-review/review.json), [worker](practice/runtime-evidence/foundation-question-review/worker-grading.json), [check](practice/runtime-evidence/foundation-question-review/check.json).

## Nguồn đối chiếu

- HTTP safe/POST/401/content semantics: [RFC9110](https://www.rfc-editor.org/rfc/rfc9110.html). Rate limit429: [RFC6585 §4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4).
- Python mappings và môi trường: [csv](https://docs.python.org/3/library/csv.html), [venv](https://docs.python.org/3/library/venv.html).
- Phân loại timeout theo hợp đồng client: [HTTPX timeouts](https://www.python-httpx.org/advanced/timeouts/). Không từ đó suy mọi SDK có cùng timeout defaults.
- Rò rỉ và preprocessing: [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html). Nhóm thực thể/folds: [cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html). Precision/recall/F1 và mẫu số0: [model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html).

Các URL được đọc bằng công cụ web; không gọi đây là một lượt GET trực tiếp hoặc chép bài tập của nguồn vào ngân hàng. Không dùng câu đã được nhìn/điều chỉnh để cam kết chất lượng trên test giữ riêng.

Tiếp theo: rà llm-basics rồi RAG/SQL/safety/agents/ops/graph và thẻ tương ứng; đề thay trùng phải có nhiệm vụ khác, không chỉ đổi số hoặc bối cảnh. Không seed/deploy lô này.
