# Chín đề thay An toàn và Agent/MCP

Đã viết thêm5 câu safety và4 câu agents tại [bản nháp đầy đủ](question-replacement-drafts-03.json). Cộng hai lô trước là22/29 đề thay đã có stem/options/answer/explanation, còn7 đề LLMOps/Graph. Đây là số đề đã viết, không phải số đã nghiệm thu hoặc số câu trùng cuối cùng. Chưa áp dụng vào YAML, ID, D1 hoặc production.

## Old→new dự kiến

| Vị trí | ID cũ | ID mới dự kiến | Kỹ năng mới |
|---|---|---|---|
| safety Q11 | `s_2c00ee30e500c57f` | `s_b54895448ad72aba` | Đối chiếu purpose/version của consent record theo policy giả định. |
| safety Q38 | `s_6b9f2e544168f0c3` | `s_cb9ff2d078ed5a3b` | Phân biệt CSV quoting với cách consumer diễn giải công thức. |
| safety Q29 | `s_4c9274aaefe7bb91` | `s_f51989f8db39ac2e` | Chọn textContent cho text thuần; phân biệt dữ liệu với HTML được parse. |
| safety Q32 | `s_8d4087632d31a848` | `s_64463b281f7bdf7c` | Tính FPR theo actual-negative từng nhóm, không chia cho toàn nhóm. |
| safety Q37 | `s_9034c9e137e13137` | `s_ca32f4f23b532492` | Đối soát deletion ledger sau restore trước mở đường phục vụ. |
| agents Q24 | `s_c1114ea254d46c14` | `s_82257ebcf8e5cd97` | Phân biệt cancel_requested với trạng thái terminal và late side effect. |
| agents Q32 | `s_fe3496222dab66ad` | `s_326179439ed79d3d` | Kiểm invariant structuredContent/text JSON theo hợp đồng app. |
| agents Q23 | `s_2c140d246ac9c21f` | `s_f2807d2d718fa593` | Phân biệt tool trùng tên qua identity kết nối/server do host quản lý. |
| agents Q50 | `s_f32e302517f92a9f` | `s_7c3fb593fe5d404c` | Notification không có JSON-RPC response; muốn ack phải có request/method thích hợp. |

Anchor ID của `agents.yaml` là domain `agents-mcp`. Type/difficulty giữ theo vị trí cũ, chưa phải độ khó đã được đo trên người học. Không có ID mới nào được ghi vào ngân hàng hiện hành.

## Review lại để không tạo câu trùng mới

Nháp đầu của agents Q23 hỏi readOnlyHint không cưỡng chế quyền. Đọc đầy đủ agents Q15 cho thấy đáp án và distractor đã kiểm khá trực tiếp điều này, nên đã bỏ hướng đó và thay bằng namespace tool nhiều server. Bản nháp/helper/receipt trước thay được giữ nguyên trong thư mục bằng chứng. Đây là điều chỉnh đề xuất trước duyệt, không thay câu học hiện hành hoặc sửa lịch sử review cũ.

Các câu gần đã đọc lại gồm agents Q2/Q9/Q15/Q21/Q25/Q28/Q29/Q30/Q35/Q42/Q48 và safety Q5/Q7/Q14/Q20/Q36:

- Consent-purpose là record xử lý dữ liệu theo policy bài; agents Q35 kiểm approval cho hành động tool. Bản nháp nêu rõ hai loại bằng chứng không thay nhau và không tuyên bố tuân thủ pháp lý.
- CSV/HTML là output sink, khác safety Q20 về văn bản retrieval dẫn model thực thi tool. CSV parser đúng không tự làm spreadsheet coi ô là text; textContent có mục tiêu khác rich HTML sanitizer.
- FPR yêu cầu chọn mẫu số actual-negative và tính2/10,3/20; safety Q7/Q36 chủ yếu yêu cầu cỡ mẫu/giới hạn suy rộng, không tính loại lỗi điều kiện này.
- Restore gate xử lý dữ liệu đã xóa bị đưa lại từ backup; safety Q14 kiểm propagation trên nguồn/dẫn xuất đang hoạt động. Không chỉ đổi tên cache thành backup mà giữ cùng đáp án: đề mới có thứ tự đóng gate→replay ledger hiện hành→kiểm→mở phục vụ.
- Cancel request có thể nhận nhưng cleanup còn chạy; agents Q25/Q30/Q48 kiểm retry/crash/checkpoint của tác vụ. Không suy cancellation là rollback hoặc đánh đồng pending với terminal.
- Structured/text consistency là invariant hai biểu diễn của cùng result, khác input schema ở agents Q28 hoặc model kể thành công khi tool lỗi ở Q42. MCP không yêu cầu mọi text đều là JSON; đề cố định hợp đồng app này.
- Namespace tool phân biệt hai đích có cùng tool/display name, khác agents Q29 về mô tả hai chức năng gần nghĩa. Agents Q9 cho topology host/client/server, chưa hỏi khóa catalog khi tên va chạm.
- Notification không có response khác agents Q2 về correlation ID tool_use/tool_result và Q21 về revision compatibility. HTTP202 trong probe chỉ xác nhận nhận thông điệp, không xác nhận nghiệp vụ.

Chưa coi đối chiếu các câu gần nhất là audit ngữ nghĩa hoàn tất toàn350 câu. Nếu phát hiện câu khác kiểm chính thao tác mới, đề nháp vẫn phải đổi.

## Bằng chứng thực hành

[Receipt hiện hành](practice/runtime-evidence/question-semantic-review/replacement-drafts-03-final.json) nối hash về [receipt trước chỉnh namespace](practice/runtime-evidence/question-semantic-review/replacement-drafts-03.json). Tám nhóm không đổi giữ nguyên kết quả đã chạy; riêng namespace được chạy mới bằng hai MCP client/server thật. Không ghi đè receipt cũ hay chạy lại các nhóm không liên quan chỉ để đổi số đếm.

- **Chrome thật + DOMPurify3.5.0:** payload img/onerror chạy khi gán raw innerHTML; textContent tạo0 child element và giữ nguyên text. Sanitizer đang cài loại onerror, không làm probe tăng thêm. Không cho mạng ngoài; đây là private DOM fixture, chưa phải mọi route app hoặc một cuộc kiểm XSS đầy đủ.
- **CSV chuẩn Python:** QUOTE_ALL ghi `"=1+1"`, parser đọc lại vẫn là `=1+1`. Chưa chạy Excel/LibreOffice vì máy chưa có spreadsheet engine. Kết quả chứng minh quoting không đổi giá trị ô, chưa kiểm consumer hoặc giải pháp khử công thức. Không nhận prefix bất kỳ an toàn trên mọi ứng dụng.
- **FPR/policy/restore:** phân số chính xác cho A=20%,B=15%; policy giả từ chối analytics với grant newsletter, vẫn có ca newsletter hợp lệ để tránh deny-all. SQLite backup API restore D1/D2 thật vào DB memory, gate chặn đọc trước replay, sau áp ledger chỉ phục vụD2. Chưa kiểm index/cache hoặc xóa vật lý mọi bản sao.
- **Asyncio thật:** task nhận cancel, còn ở cleanup chưa terminal, có synthetic late write trước khi hoàn tất cancelled. Không gọi dịch vụ có side effect thật và không suy đã kiểm distributed cancellation/rollback.
- **MCP SDK thật:** stdio tool trả count4 trong structured result và text JSON nhất quán; mutation text thành5 chỉ thực hiện ở client fixture để kiểm invariant. HTTP notification không id với method probe nhận202/body rỗng, không có JSON-RPC result/error. Private HTTP server đã dừng.
- **Namespace mới:** hai stdio server cùng binary quảng bá cùng tên và cùng3 tool name, tạo6 entries. Khóa chỉ theo tool name có3 giá trị, display name có1; khóa host connection identity + tool name giữ đủ6. Cả hai client thuộc fixture đã đóng; không nhận đã audit identity/authorization của host production.

Kiểm hiện hành: `python content/tracks/ai-eng/practice/check_question_replacement_batch03_final.py --check`. Cần `AI_CHECK_DEPS` trỏ tới private Python dependencies như các lượt MCP trước. Helper ban đầu là bằng chứng lịch sử cho bản nháp trước chỉnh namespace, không dùng để ghi lại snapshot hiện hành.

## Nguồn và prerequisite còn thiếu

Đã đối chiếu [JSON-RPC notification](https://www.jsonrpc.org/specification#notification), [MCP tools/output schema/namespaces](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [DOM textContent](https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent) và [asyncio cancellation](https://docs.python.org/3/library/asyncio-task.html#task-cancellation). Rủi ro spreadsheet cần đối chiếu [OWASP CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection) cùng consumer thực tế; serialization receipt không thay việc đó.

Các prerequisite mới được ghi ở từng draft nhưng chưa thêm vào library/learn: consent-purpose, CSV/HTML sink, FPR theo confusion table, restore gate, cancellation acknowledgement, structured/text result, multi-server namespace và notification lỗi. Chưa đưa các câu vào checkpoint trước bài dạy; chưa xin duyệt cả lô29 khi còn7 đề chưa viết và audit xuyên bank còn dở.
