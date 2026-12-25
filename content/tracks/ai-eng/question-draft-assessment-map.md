# Đề xuất xếp 29 câu nháp sau bài chuẩn bị

Đây là đề xuất cho **29 câu thay đang chờ duyệt**, không phải bản đồ đã nghiệm thu của toàn bộ 350 câu. [Bảng máy đọc](question-draft-assessment-map.json) giữ old ID, proposed ID, difficulty, domain, bài cần học/đọc và checkpoint sớm nhất của từng câu. Không sửa bank, path, field YAML hoặc ID; chưa áp dụng runtime.

Các chủ đề prerequisite đã có bài và ví dụ chạy theo [teaching chain tám transition](practice/runtime-evidence/teaching-review-chain.json). Tuy nhiên, đọc bài nhiều mục không tự chứng minh người học đã luyện mọi kỹ năng của bài đó. Trước khi dùng từng đề, cần giao rõ phần đọc tương ứng và yêu cầu lưu kết quả thực hành; không chỉ dựa vào số bậc/difficulty hoặc trạng thái đã mở bài.

| Câu nháp | Phần chuẩn bị cần kiểm | Checkpoint sớm nhất đề xuất |
|---|---|---|
| foundations #39 | Python dữ liệu; parser CSV có quoted delimiter/newline | python-api-checkpoint |
| foundations #40 | HTTP/API; 202 pending khác kết quả export hoàn tất | python-api-checkpoint |
| foundations #41 | HTTP và xử lý lỗi; Retry-After dạng ngày trong deadline | python-api-checkpoint |
| llm-basics #35 | Attention **và** embedding; hai nghĩa query ở hai tầng | llm-foundations-checkpoint |
| llm-basics #32 | Pydantic chuẩn bị; strict Python input khác ép kiểu | llm-foundations-checkpoint |
| rag #45 | Document ingestion; version/hash và Unicode code-point span | **rag-data-checkpoint** |
| rag #46 | Retrieval worked example; exact-neighbor recall khác relevance recall | rag-checkpoint |
| rag #43 | Chunk/retrieve; RRF theo hạng và hằng số đề cho | rag-checkpoint |
| rag #41 | Retrieval worked example và eval; MRR cutoff/no-hit, mẫu số toàn query | rag-checkpoint |
| rag #32 | Embedding và retrieval; role query/document theo contract | rag-checkpoint |
| text-to-sql #29 | SQL và semantic grain; hai amount bằng nhau không được SUM DISTINCT | sql-apps-checkpoint |
| text-to-sql #38 | SQL minimum/lab; NULL trong NOT IN và NOT EXISTS | sql-apps-checkpoint |
| text-to-sql #36 | SQL lab; LEFT JOIN với ON khác WHERE/OR NULL | sql-apps-checkpoint |
| safety #11 | PII/quyền; consent đúng purpose/version theo policy giả định | safety-ethics-checkpoint |
| safety #38 | Injection boundaries; quote CSV khác kiểu ô spreadsheet | safety-ethics-checkpoint |
| safety #29 | Injection boundaries; textContent khác HTML sink | safety-ethics-checkpoint |
| safety #32 | Bias/error analysis; FPR chia actual-negative của từng nhóm | safety-ethics-checkpoint |
| safety #37 | Freshness và PII; deletion ledger/restore gate, lỗi phải giữ cổng đóng | safety-ethics-checkpoint |
| agents #24 | Loop/state **và orchestration**; cancel request khác terminal/cleanup | **workflow-reliability-checkpoint** |
| agents #32 | MCP và contract test; structuredContent/outputSchema/text invariant của app | agents-mcp-checkpoint |
| agents #23 | MCP; identity server do host quản lý khác display name | agents-mcp-checkpoint |
| agents #50 | MCP/JSON-RPC và contract; notification không ID không có response | agents-mcp-checkpoint |
| llmops #7 | Tracing/redaction; timeline song song và dependency/join | ops-evaluation-checkpoint |
| llmops #20 | Ops cost; N gồm request đầu, hòa vốn khác rẻ hơn | **ops-portfolio-checkpoint** |
| llmops #18 | Tracing/redaction; exporter lọc outcome làm lệch mẫu số | ops-evaluation-checkpoint |
| llmops #40 | Ops eval/rubric; paired win/loss/tie khác accuracy | ops-evaluation-checkpoint |
| graph #14 | Cypher và graph basics; path bag khác unique endpoint | graph-optional-checkpoint — tùy chọn |
| graph #24 | Cypher và graph basics; property động, parameter và allowlist | graph-optional-checkpoint — tùy chọn |
| graph #27 | Phần RDF trong graph-decision, sau graph basics/graph-graphrag | graph-optional-checkpoint — tùy chọn |

Các mốc in đậm đặc biệt dễ xếp quá sớm: rag #45 không ở checkpoint RAG đầu; agents #24 không dùng ngay ở checkpoint MCP trước chương reliability; llmops #20 chờ lesson ops-cost của chương portfolio. Với rag #41 phải giao phần MRR của retrieval-worked-example, vì guide eval hiện chủ yếu dẫn bài rubric. Ba câu graph không tham gia điều kiện qua bậc bắt buộc.

## Giới hạn code hiện tại và đề xuất riêng

Đã đọc `worker/exam.ts`, hàm `createExam`: pool lấy câu `active=1` theo track rồi lọc **domain**; short test ưu tiên câu sai/chưa làm và bốc ngẫu nhiên. API nhận track/mode/count/domain, chưa có lọc theo chapter hoặc prerequisite. Do đó bảng trên **chưa được app cưỡng chế**: foundations dùng ở hai chapter B1, rag ở hai chapter B3, agents-mcp ở hai chapter B5 và llmops ở hai chapter B6. Bốc cùng domain không bảo đảm câu đã được dạy trước checkpoint. Không gọi một lượt domain test là bằng chứng đã kiểm đúng mốc chương.

Đề xuất code để xem xét riêng trước khi áp dụng các đề: một registry allowlist theo checkpoint được kiểm ở server, dùng ID câu ổn định và không để client gửi ID tùy ý ngoài tập của checkpoint. Kiểm chapter/domain, câu active, optional và số lượng trước tạo bài; thiếu câu hợp lệ phải báo rõ, không bù bằng câu của chapter sau. Bài thi toàn track vẫn dùng blueprint riêng. Không thêm field mới vào YAML ở lượt này.

Trước khi triển khai cần chốt phạm vi registry cho **toàn bộ 350 câu**, không chỉ 29 nháp; cập nhật sau các quyết định 42 target xuyên bank và bốn stem sai/mơ hồ còn chờ. Cần kiểm server từ chối checkpoint/track không khớp, không nhận câu tương lai, không bù từ graph tùy chọn, và giữ nguyên khả năng đọc bài thi/lịch sử cũ. Đây là đề xuất, chưa có patch schema/API/UI hay kiểm thử runtime cho registry.

## Phạm vi đã đối chiếu

29 hàng khớp đủ bốn file đề nháp; old→new dùng đúng domain thực (`agents.yaml` có domain `agents-mcp`). Các lesson/checkpoint tồn tại, prerequisite đứng trước checkpoint, domain checkpoint khớp bank và ba hàng graph được đánh dấu optional. Các bài chuẩn bị có hash phiên bản hiện hành. Kiểm Node độc lập vẫn xác nhận 350 câu/29 proposed ID, không đổi câu hiện hành. Không coi kiểm cấu trúc này là đánh giá độ phân biệt, cân bằng độ khó hoặc hoàn tất rà trùng ý.
