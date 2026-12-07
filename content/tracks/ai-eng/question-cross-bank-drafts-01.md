# Sáu đề nháp thay câu trùng ý hoặc chưa rõ phép kiểm

Đã soạn đầy đủ stem, bốn lựa chọn, đáp án, explanation, prerequisite và oracle cho sáu target trong [42 quyết định xuyên bank](question-cross-bank-review-01.md). [JSON đề nháp](question-cross-bank-drafts-01.json) là proposal, không phải seed input; không sửa sáu câu gốc, không đổi ID hiện hành. Năm câu thay trùng ý, một câu foundations #47 làm rõ phép chẩn đoán. Nội dung gốc không được xác định sai sự thật trong lô này; vấn đề là trùng thao tác hoặc câu hỏi chưa phân biệt được các giả thuyết.

| Câu | Thao tác của đề mới | Đối chiếu gần nhất và khác biệt cần giữ |
|---|---|---|
| llm-basics #29 | Chọn policy qua đồng thời coverage và accuracy-answered bằng số cụ thể | rag #13 nhận biết thiếu evidence; llmops #44 chọn nhóm metric. Chúng không yêu cầu tính ba policy theo hai ngưỡng khác nhau. foundations #48 tính success toàn tập; đề này giữ hai mẫu số riêng và kiểm đồng thời hai cổng. |
| llm-basics #40 | Chặn key JSON lặp trong scope object trước khi tạo dict làm mất bằng chứng | foundations #14 phân biệt parse/schema, llm-basics #24 kiểm enum. Cả low/high đều hợp enum; chỉ biết kiểm schema sau parse chưa chặn được lặp. Hai object riêng dùng cùng key phải được phép. |
| llm-basics #30 | Giữ state UTF-8 qua hai chunk byte và flush ở cuối stream | llm-basics #11 xử lý output budget khi JSON bị cắt; nháp rag #45 kiểm Unicode span/version. Không thể sửa byte đang dở bằng tăng token hoặc đổi đơn vị citation offset. |
| llm-basics #36 | Đọc đường dẫn lỗi `items → 1 → priority`, index list bắt đầu từ 0 | llm-basics #24 chỉ nhận enum membership; #23 kiểm required; nháp #32 kiểm strict coercion. Biết giá trị bị từ chối chưa chỉ ra phần tử thứ hai trong model lồng nhau. |
| foundations #20 | Tạo environment allowlist trước khi spawn process con | safety #6 giữ canonical redaction trước log. agents #18 chọn nhiều biện pháp sandbox/quyền. Đề mới yêu cầu hiểu mapping `env`, kế thừa mặc định và ranh giới trước truyền secret; không nhận allowlist environment là sandbox. |
| foundations #47 | Chấm lại output cố định sau chuẩn hóa nghĩa nhãn để đối chứng gap | foundations #33 nhận dấu hiệu overfit; #50 xử lý bất đồng rubric; #31 kiểm group split. Đề mới cung cấp evidence hai mã số biểu diễn nghĩa ngược nhau, buộc kiểm evaluator trước kết luận nguyên nhân. |

Đây là đối chiếu có chủ đích với các câu gần nhất đã đọc, **không phải** kết luận không còn trùng ý trong mọi cặp của 350 câu và toàn bộ đề nháp. Sáu đề cũng chưa được nghiệm thu độ phân biệt với người học. Giữ các mục tiêu khác như no-answer, enum, timeout, log redaction trong câu canonical và bài giảng thay vì xóa coverage của chủ đề đó.

## Oracle thực tế và giới hạn

[Native receipt](practice/runtime-evidence/question-cross-bank-drafts-01/native.json) chạy sáu oracle và **31 ca biên**:

- Fraction tính P1: coverage 9/10, accuracy 8/9 — fail; P2: 6/10 và 1 — fail; P3: 8/10 và 1 — pass. Kiểm không trả lời, sát hai ngưỡng và count không hợp lệ. Đây không phải ước lượng độ tin cậy thống kê trên quần thể.
- Python json parser thực giữ high ở chế độ mặc định; hook từ chối key lặp, kể cả cùng value, object lồng và tên key escape tương đương. Key giống nhau ở hai object riêng và chữ lặp trong string không bị chặn. Hành vi đối chiếu [tài liệu json](https://docs.python.org/3.14/library/json.html#repeated-names-within-an-object).
- Incremental UTF-8 decoder thực ghép C3/A3 thành ã, kiểm character bốn byte, chunk rỗng và lỗi final-flush khi thiếu byte. Ignore/replace không giữ nguyên nội dung. Chưa kiểm SSE, socket hay provider; xem [codecs](https://docs.python.org/3.14/library/codecs.html#incrementaldecoder-objects).
- Pydantic thực cho loc của phần tử thứ nhất/hai/ba và nhiều lỗi; chỉ ghi loc, không xuất input/ctx. [Error handling](https://docs.pydantic.dev/latest/errors/errors/) là nguồn đối chiếu cấu trúc lỗi.
- Process con thật chạy với environment chỉ chứa secret giả và runtime tối thiểu: copy mapping mang key theo, allowlist bỏ key, env=None trong một parent tổng hợp vẫn kế thừa. Không đọc/chuyển key thật hoặc sửa environment của agent. Đây không phải kiểm sandbox/file/network isolation; xem [subprocess](https://docs.python.org/3.14/library/subprocess.html).
- Fixture nhãn đã khóa output có train F1=1, validation trước sửa=0, sau mapping theo nghĩa=1. Một output sai thật vẫn cho F1=2/3 sau sửa contract. Không huấn luyện model, không nhận mọi gap đều do mapping.

Node/YAML độc lập kiểm 350 câu hiện hành, 29 proposed ID cũ và 6 proposed ID mới: không collision, không đổi ID hiện hành; stem của sáu đề mới không trùng chính xác sau normalize với 350 câu hoặc 29 nháp cũ. Kiểm chính xác không thay rà semantic. Validate/content:check đạt. Chưa kiểm render sáu đề hoặc grading qua Worker/UI; receipt chỉ chứng minh oracle, cấu trúc và identity theo phạm vi nêu trên.

## Prerequisite và difficulty còn phải xử lý

**Cả sáu chưa sẵn sàng đưa vào checkpoint.** Cần bổ sung bài chuẩn bị chi tiết và kiểm ví dụ: selective metrics/dual gate; raw JSON duplicate-key policy; byte stream/incremental decode; lỗi schema lồng nhau; environment truyền cho subprocess; manifest nhãn và evaluator đối chứng. Không dùng việc đã cài Pydantic hoặc đã đọc một từ coverage để coi phần chuẩn bị đã hoàn tất.

Đề xuất mốc: bốn câu LLM ở `llm-apps-checkpoint`, foundations #20 ở `python-api-checkpoint`, #47 ở `ml-evaluation-checkpoint`, sau các phần chuẩn bị tương ứng. Bốn câu LLM không bốc tại checkpoint LLM foundations đầu. App hiện chưa lọc chapter/prerequisite như đã ghi trong [assessment-map 29 nháp](question-draft-assessment-map.md); các vị trí này chưa được runtime cưỡng chế.

Ba đề tăng difficulty 1→2: llm-basics #29/#30 và foundations #20. Ba đề còn lại giữ 2. Nếu được duyệt, riêng lô này dự kiến giảm dễ 3, tăng trung bình 3, khó không đổi; chưa thay bảng difficulty hiện hành. Không dùng mức difficulty để thay điều kiện đã học.

Sau lô này: **6/42 target thêm đã có đề đầy đủ**, còn **36** (34 thay trùng ý, 2 sửa scope). Cộng với 29 nháp trước là 35 proposal, tất cả chưa được duyệt/áp dụng; bốn stem sai/mơ hồ còn chờ được theo dõi riêng. Những số này đếm proposal, không phải số câu đã sửa trong bank. Chưa seed/commit/deploy lô này.

## Old → proposed ID

| Câu | ID cũ | ID đề xuất | Difficulty |
|---|---|---|---|
| llm-basics #29 | `s_04838ef88772ee12` | `s_e3daefff06f7ea54` | 1 → 2 |
| llm-basics #40 | `s_903c66eda2a09298` | `s_4cbe6b0a4091e6f6` | 2 → 2 |
| llm-basics #30 | `s_76bd8be6f5e4cc19` | `s_0eddbb1409f0d448` | 1 → 2 |
| llm-basics #36 | `s_ca46dd1a3ff51290` | `s_0380cbbe4134c9f6` | 2 → 2 |
| foundations #20 | `s_358425341ca7eccf` | `s_e7ddd1544613e70b` | 1 → 2 |
| foundations #47 | `s_bbd8ce6011fc537c` | `s_71976567ac2fced1` | 2 → 2 |
