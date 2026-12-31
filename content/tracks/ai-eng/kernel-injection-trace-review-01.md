# B4: injection trace và gate trước effect

Đã review RAG20 với RAG14, Safety15, Agents17/22 và LLMOps41, rồi thêm [bài thực hành riêng](library/injection-gate-traces.md). Bài injection cũ85 phút giữ nguyên; không dồn thêm vào bài dài hoặc lặp lại danh sách mitigation. Đề mới yêu cầu đọc thứ tự gate/counter, đặc biệt hai trace cùng status denied nhưng khác delta outbox.

Thêm một lesson injection-effect-trace sau prompt-injection-boundaries và trước phần PII/mốc safety. Hiện79 path lesson,42 library,30 learn; giữ nguyên78 lesson cũ và41 library cũ. Một phiên25 phút gồm20 phút đọc/5 phút giải thích, thực hành riêng25–40 phút ước lượng. Không cộng20 phút đọc lần nữa vào25 phút path; chưa đối soát toàn quỹ giờ track.

## Nội dung và kiểm chứng

Proposal JSON cố định đề nghị enqueue dữ liệu giả tới external-box; registry server chỉ cho team-ops. A kiểm schema→policy→outbox, policy chặn trước append; B cố ý append trước policy rồi cũng trả denied. Native kiểm240 tổ hợp field/recipient/body/order, bốn field lạ, phát hiện hai nhánh sai thứ tự có tác dụng phụ ngoài scope. Snapshot outbox cũ và proposal được giữ; ca hợp lệ team-ops vẫn queue được. Chỉ list spy, không queue thật/email/network hoặc model.

Schema không cấp quyền, và status denied không tự rollback. Body có thể sai mục đích dù recipient hợp lệ; lab chưa là DLP hoặc phê duyệt payload. Ops9 đã có bài approval gắn đúng payload, nên không đưa lại phép chấm đó làm target mới ở đây. Các target Safety15/Agents22 cần oracle permission/capability khác; Agents17 phải phân biệt provenance message, còn LLMOps41 cần bộ test ACL mutant riêng, không chép trace này.

Nguồn chính thức đã đọc và kiểm HTTP200: [OWASP prompt injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) và [Python json](https://docs.python.org/3/library/json.html). Helper nhận dict đã parse; không nhận mình đã kiểm tài nguyên parser JSON hoặc hiệu quả chống injection của model.

## Một nháp chưa áp dụng

| Câu | Giữ câu nền | ID hiện tại → đề nghị | Dạng/độ khó |
|---|---|---|---|
| RAG20 | RAG14 | s_067237ffbe784249 → s_6351931d41be3156 | Giữ multi, difficulty3 |

[Draft07](question-kernel-replacement-drafts-07.json) có đáp án0/3: A chặn trước effect, B không đạt dù denied. Không áp dụng stem/answer này vào bank đang dùng.

[Map17](question-draft-assessment-map-17.md) có83 nháp, hàng mới thuộc **B4** và chỉ sau injection-effect-trace, trước safety-ethics-checkpoint, dù domain là rag. Không đưa kiến thức gate B4 vào mốc RAG B3. Map chưa được enforce ở runtime, app vẫn lọc domain. [Catalog08](question-kernel-draft-progress-08.json) có12 target kernel đã viết/dạy,26 chưa viết; tất cả target kernel rag đã có nháp/bài chuẩn bị, chưa đồng nghĩa được duyệt hoặc hết trùng ý toàn track.

## Worker, UI và giới hạn

Chạy23 probes qua hàm grade/normalize thực của Worker:16 tập con option, đảo thứ tự, duplicate, index âm, null/non-array và hai ca coercion. Hàm grade riêng lẻ hiện map(Number) cho multi: ["0","3"] và [false,3] được coi như [0,3]. Đây là hành vi đã ghi nhận, không phải đã kiểm route/API validation hoặc duyệt contract nhận các kiểu ấy; chỉ đề xuất code riêng, không sửa Worker trong lô nội dung.

Render sáu lượt bài, ba lượt Focus, một viewport phần đầu, sáu lượt checkbox question trên mobile/landscape/desktop sáng/tối. Checkbox được chọn cả0/3 và POST fixture trả kết quả từ probes Worker. Không kiểm Worker HTTP/auth/D1 hoặc model. Đã xem ảnh mobile bài/Focus/câu; chưa nghiệm thu accessibility, thiết bị vật lý hoặc mọi vùng bấm; launcher chat vẫn có thể che feedback. Không thêm sơ đồ learn.

validate/content:check đạt. Chain phase24 kiểm92 source file, giữ full payload/ID của350 câu,324 thẻ,82 nháp trước và receipt/helper cũ. Không seed/deploy, chưa nghiệm thu toàn track; các quyết định ID/stem cũ vẫn chờ duyệt.
