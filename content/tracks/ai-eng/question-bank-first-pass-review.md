# Vòng review đầu tiên của toàn bộ ngân hàng câu hỏi AI

Đã đọc và review350/350 câu hiện hành. Kiểm bằng script tổng hợp
[question-first-pass-audit](practice/runtime-evidence/question-first-pass-audit.json):
350 ID trước/sau mỗi lô giống nhau, không trùng ID;88 nguồn giảng khớp tại thời điểm kết thúc vòng review câu hỏi.
Các sửa thẻ sau đó được nối vào [manifest nội dung hiện hành](practice/runtime-evidence/content-review-chain.json)
và [audit hiện hành](practice/runtime-evidence/content-review-current-audit.json), giữ nguyên receipt câu hỏi cũ.
Script audit vòng đầu có guard nguồn tại thời điểm đó; không chạy lại để ghi đè receipt lịch sử sau khi sửa thẻ.
Không suy hoàn tất review câu chữ thành hết trùng ý hoặc nghiệm thu toàn track.

| Bank | Câu | Ca chấm worker | Lượt UI desktop/mobile/dark | Báo cáo |
|---|---:|---:|---:|---|
| foundations |50|350|150|[Nền tảng](foundation-question-review.md)|
| llm-basics |40|296|120|[LLM](llm-question-review.md)|
| rag |50|362|150|[RAG](rag-question-review.md)|
| text-to-sql |40|280|120|[SQL](sql-question-review.md)|
| safety |40|280|120|[An toàn](safety-question-review.md)|
| agents |50|359|150|[Agents/MCP](agents-question-review.md)|
| llmops |50|368|150|[LLMOps](llmops-question-review.md)|
| graph |30|219|90|[Graph tùy chọn](graph-question-review.md)|
| Tổng |350|2.514|1.050|Các receipt riêng, không một lần chạy đồng thời toàn bank|

Các lô giữ stem/type/difficulty/thứ tự/ID, sửa lời giải và trộn lựa chọn với answer tương ứng.
LLM Q2/Q8 có sửa chữ lựa chọn đúng đã mô tả trong báo cáo riêng;
không gọi đó là chỉ đảo vị trí. Các kiểm native/replay và giới hạn nằm trong từng báo cáo.
Chấm tự luận có stub riêng, không là đo chất lượng model. Validate/content:check từng lô đạt.

## Việc còn lại

1.29 nhóm nghi trùng ý đã ghi, chưa audit hết xuyên bank. Cần xác định các năng lực thực sự khác
   và viết đề thay cụ thể, không đổi ví dụ bề mặt hoặc xóa câu để đủ số.
2. Bốn stem còn cần quyết định vì thay sẽ đổi ID: LLM Q8 (hai ngôn ngữ), agents Q4 (forced tool
   có điều kiện hỗ trợ), agents Q13 (issuer/audience), LLMOps Q13 (root cause thiếu trace).
   Các đề thay có old→new trong artifact pending được các báo cáo liên kết. Chưa áp dụng.
3.23 trường hợp thẻ trong card-migration-map và review chi tiết các thẻ vẫn là phần riêng;
   audit350 câu không chứng minh ID thẻ khớp bản legacy hoặc toàn324 thẻ đã nghiệm thu.
4. MCP SDK fixture trả unknown-tool thành tool execution error trong khi spec xếp protocol error;
   cần raw-wire contract check/điều chỉnh riêng.26 ca transport không là chứng nhận tuân thủ toàn spec.
5. Chất lượng LLM thật, độ khó trên người học và tiêu chí nghiệm thu toàn curriculum chưa được
   chứng minh bởi mock/replay, source hashes hoặc số lượng câu đủ.

Không seed/deploy ba lô agents/LLMOps/graph này. Bản phát hành34 câu tại `ba65249`
đã được triển khai và kiểm production theo phạm vi riêng, không phải toàn350 câu.
