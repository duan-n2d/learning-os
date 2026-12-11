# Kiểm Cypher, MCP và render thật — 03/12/2026

Đã chạy Neo4j thật, MCP client/server qua hai transport thật và render đủ 30 sơ đồ bằng Chrome trên giao diện React/CSS/SVG của app. Đã sửa 16 tệp sơ đồ, giữ nguyên nội dung thẻ/câu hỏi và mọi ID lesson. Chưa seed hoặc migrate;23 trường hợp ID từ triển khai ban đầu vẫn giữ trạng thái chờ xử lý riêng, không khôi phục thẻ trùng.

| Hạng mục | Kết quả | Bằng chứng |
| --- | --- | --- |
| Neo4j Community2026.10.2, Bolt TCP |15/15 kiểm tra|[JSON](practice/runtime-evidence/cypher-results.json)|
| MCP SDK2.3.0, protocol2026-07-28, stdio subprocess |13/13|[JSON](practice/runtime-evidence/mcp-results.json)|
| MCP SDK2.3.0, protocol2026-07-28, Streamable HTTP loopback |13/13|[JSON](practice/runtime-evidence/mcp-results.json)|
| Desktop1440×1000 |206/206 bước,30/30 bài|[Kết quả render](practice/runtime-evidence/render-results.json)|
| Mobile390×844 |206/206 bước,30/30 bài; kiểm góc trái/phải cuối bài|[Ảnh mobile](practice/runtime-evidence/overview/mobile-1.png)|
| Dark desktop |30/30 trạng thái cuối bài|[Ảnh dark](practice/runtime-evidence/overview/dark-1.png)|
| Hoạt ảnh bật |30/30 bài có dot chuyển động ở một bước flow thực tế|[Vị trí dot](practice/runtime-evidence/render-results.json)|

## Cách chạy và phạm vi

Cypher chạy trên instance mới trong thư mục tạm, bind127.0.0.1:17687, Java portable, không cài Windows service hoặc dùng database công việc. Truy vấn CREATE và năm nhóm MATCH/WHERE/RETURN/parameter lấy trực tiếp từ bài giảng; thêm ca hết hiệu lực, cùng tên khác ID, nạp CREATE lặp và cleanup theo run ID. Script từ chối DB đã có dữ liệu; chỉ dọn node do chính lần kiểm tạo.

MCP dùng tiến trình server riêng cho stdio và HTTP127.0.0.1:17881, có tools/resources/prompts thật của SDK. Tool SQL thực thi SQLite với authorizer trên dữ liệu tenant A, không lấy oracle làm output. Dữ liệu synthetic; không gọi LLM/API trả phí. Kiểm cấm nguồn tenant khác, thiếu argument, tool không tồn tại, DELETE bị chặn và query tenant B không trả dữ liệu.

Render dùng chính component Diagram và LessonScreen của app, không vẽ lại SVG bằng một renderer khác. Browser route cấp YAML hiện tại cho API chỉ trong phiên test, bao gồm chặn PUT progress; không nạp D1 và không ghi lịch sử học. Đây là kiểm frontend thật với dữ liệu cấp riêng, chưa là kiểm seed/worker/D1 end-to-end. Source SHA-256 của30 YAML giống nhau giữa lượt kiểm trạng thái và lượt hoạt ảnh, đồng thời khớp file sau sửa.

Kiểm tự động: chữ trong box, node/nhãn trong viewBox, node chồng nhau, caption che node/nhãn khác, số node/cạnh đúng trạng thái nguồn và tràn ngang toàn trang. Tổng442 trạng thái sau sửa có0 lỗi trong các điều kiện này và0 pageerror JavaScript. Lượt đầu có239 lần ghi nhận va chạm lặp theo bước/viewport ở13 sơ đồ; đó không phải239 lỗi nội dung độc lập.

Đã xem ảnh của mọi bước desktop trên30 contact sheet, đủ30 cặp mobile trái/phải và30 ảnh dark cuối bài, không lấy mẫu bài. Khung sơ đồ mobile có cuộn ngang theo CSS hiện tại để giữ chữ đọc được; không coi phần ngoài một góc cuộn là bị mất khỏi SVG. Hoạt ảnh kiểm sau một chu kỳ SMIL khởi động1.6 giây, so vị trí dot tương đối với SVG qua hai lần paint; không nhầm cuộn trang thành chuyển động.

## Truy vấn Cypher đã chạy

| Ca | Kết quả thực tế |
| --- | --- |

|created-3-nodes|`[[3]]` — đạt|
|created-2-edges|`[[2]]` — đạt|
|lesson-1-list|`[["A"], ["B"], ["C"]]` — đạt|
|lesson-2-direct|`[["B"]]` — đạt|
|lesson-3-two-hop|`[["A"]]` — đạt|
|lesson-4-source-active|`[["B", "org-v1"]]` — đạt|
|lesson-5-missing-parameter|`[]` — đạt|
|lesson-5-present-parameter|`[["B"]]` — đạt|
|revoked-edge|`[]` — đạt|
|all-edges-need-active|`[]` — đạt|
|restored-active-path|`[["A"]]` — đạt|
|same-name-different-id|`[["A"], ["A2"]]` — đạt|
|knowledge-graph-lesson-inline|`[["Alice"]]` — đạt|
|create-is-not-idempotent|`[[8]]` — đạt|
|scoped-cleanup|`[[0]]` — đạt|

## Ca MCP đã chạy trên cả hai transport

| Ca | stdio | HTTP |
| --- | --- | --- |
|tools-list|đạt|đạt|
|tenant-count|đạt|đạt|
|read-permitted-source|đạt|đạt|
|deny-other-tenant|đạt|đạt|
|invalid-input-schema|đạt|đạt|
|unknown-tool|đạt|đạt|
|real-sqlite-tool|đạt|đạt|
|sql-tenant-boundary|đạt|đạt|
|sql-write-blocked|đạt|đạt|
|resources-list|đạt|đạt|
|resource-read|đạt|đạt|
|prompts-list|đạt|đạt|
|prompt-render|đạt|đạt|

## Sửa trực tiếp sau khi nhìn ảnh

| Sơ đồ | Thay đổi |
| --- | --- |
|[agent-safety-guardrails](learn/agent-safety-guardrails.yaml)|Giãn khoảng Human approval→Tools and data để caption có chỗ.|
|[attention-intuition-flow](learn/attention-intuition-flow.yaml)|Value xuất phát từ token; trọng số và value đi riêng vào tổng hợp, không vẽ trọng số sinh ra value.|
|[baseline-evaluation-loop](learn/baseline-evaluation-loop.yaml)|Bổ sung đường nhãn thật từ fixture tới bộ chấm, độc lập dự đoán baseline.|
|[chunking-and-retrieval](learn/chunking-and-retrieval.yaml)|Đưa Reranker ra nhánh riêng, không nằm trên đường query→BM25.|
|[embeddings-vector-search](learn/embeddings-vector-search.yaml)|Rút nhãn query/vector Q, loại caption che embedding/vector.|
|[function-calling](learn/function-calling.yaml)|Rút request/call/result/thực thi; tool_result không còn bị đẩy ra ngoài viewBox.|
|[graphrag](learn/graphrag.yaml)|Tách caption local/global/entities và bổ sung đầu vào global query riêng.|
|[grouped-evaluation-split](learn/grouped-evaluation-split.yaml)|Vẽ ba nhánh train/validation/test độc lập và chỉ gom ID vào manifest; không còn chuỗi train→validation→test.|
|[knowledge-graph-basics](learn/knowledge-graph-basics.yaml)|Tách SQL tables khỏi đường MATCH, đổi input thành Câu hỏi cho nhánh SQL/Cypher.|
|[llm-basics](learn/llm-basics.yaml)|Rút nhãn context để không bị đẩy vào node Context window.|
|[mcp-data-server](learn/mcp-data-server.yaml)|Rút nhãn RO, không che Policy hoặc Warehouse.|
|[mcp-protocol](learn/mcp-protocol.yaml)|Rút nhãn tạo/call/read/prompt để caption nằm gần đúng mũi tên thay trôi sang primitive khác.|
|[multi-agent-orchestration](learn/multi-agent-orchestration.yaml)|Rút nhãn giao việc ở ba nhánh worker, không đè Orchestrator.|
|[rag-failure-modes](learn/rag-failure-modes.yaml)|Đưa Guardrail ra khỏi đường LLM trả lời về user.|
|[rag-pipeline](learn/rag-pipeline.yaml)|Tách hàng return khỏi Retriever/Prompt builder; rút nhãn context.|
|[text-to-sql](learn/text-to-sql.yaml)|Rút caption result/so để không che guard/eval/warehouse.|

Ví dụ trước/sau: [RAG trước](practice/runtime-evidence/before/rag-pipeline.png) → [sau](practice/runtime-evidence/sheets/desktop-rag-pipeline.png); [function calling trước](practice/runtime-evidence/before/function-calling.png) → [sau](practice/runtime-evidence/sheets/desktop-function-calling.png).

## Từng sơ đồ:30/30

| Bài | Bước desktop | Bước mobile | Dark cuối | Ảnh mọi bước desktop |
| --- | --- | --- | --- | --- |
|agent-loop|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-agent-loop.png)|
|agent-memory-state|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-agent-memory-state.png)|
|agent-safety-guardrails|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-agent-safety-guardrails.png)|
|attention-intuition-flow|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-attention-intuition-flow.png)|
|baseline-evaluation-loop|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-baseline-evaluation-loop.png)|
|chunking-and-retrieval|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-chunking-and-retrieval.png)|
|document-update-flow|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-document-update-flow.png)|
|embeddings-vector-search|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-embeddings-vector-search.png)|
|function-calling|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-function-calling.png)|
|graphrag|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-graphrag.png)|
|grouped-evaluation-split|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-grouped-evaluation-split.png)|
|http-request-lifecycle|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-http-request-lifecycle.png)|
|injection-trust-boundaries|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-injection-trust-boundaries.png)|
|knowledge-graph-basics|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-knowledge-graph-basics.png)|
|llm-basics|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-llm-basics.png)|
|mcp-data-server|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-mcp-data-server.png)|
|mcp-protocol|9/9|9/9|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-mcp-protocol.png)|
|multi-agent-orchestration|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-multi-agent-orchestration.png)|
|pii-data-lifecycle|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-pii-data-lifecycle.png)|
|prompt-and-structured-output|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-prompt-and-structured-output.png)|
|rag-evaluation|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-rag-evaluation.png)|
|rag-failure-modes|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-rag-failure-modes.png)|
|rag-pipeline|9/9|9/9|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-rag-pipeline.png)|
|release-regression-loop|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-release-regression-loop.png)|
|sql-guarded-execution|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-sql-guarded-execution.png)|
|structured-output-validation|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-structured-output-validation.png)|
|text-to-sql|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-text-to-sql.png)|
|trace-redaction-pipeline|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-trace-redaction-pipeline.png)|
|vector-db-choices|8/8|8/8|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-vector-db-choices.png)|
|workflow-crash-recovery|5/5|5/5|đạt|[ảnh](practice/runtime-evidence/sheets/desktop-workflow-crash-recovery.png)|

## Ảnh đủ30 bài ở mobile/dark

[Mobile1](practice/runtime-evidence/overview/mobile-1.png) · [2](practice/runtime-evidence/overview/mobile-2.png) · [3](practice/runtime-evidence/overview/mobile-3.png) · [4](practice/runtime-evidence/overview/mobile-4.png) · [5](practice/runtime-evidence/overview/mobile-5.png) · [6](practice/runtime-evidence/overview/mobile-6.png).

[Dark1](practice/runtime-evidence/overview/dark-1.png) · [2](practice/runtime-evidence/overview/dark-2.png) · [3](practice/runtime-evidence/overview/dark-3.png) · [4](practice/runtime-evidence/overview/dark-4.png) · [5](practice/runtime-evidence/overview/dark-5.png) · [6](practice/runtime-evidence/overview/dark-6.png).

## Tái chạy

Xem [README thực hành](practice/README.md), [requirements đã kiểm](practice/requirements-real-check.txt), [checker Cypher](practice/check_cypher_real.py), [MCP server](practice/mcp_real_server.py), [MCP client](practice/check_mcp_real.py) và [checker browser](practice/check_diagram_render.py). Binary Neo4j/Java và package test được cài trong thư mục tạm, không thêm vào dependency ứng dụng. Không cần seed để chạy các kiểm tra này.

Nguồn kỹ thuật đối chiếu: [cài Neo4j Windows/Java](https://neo4j.com/docs/operations-manual/current/installation/windows/), [deployment center](https://neo4j.com/deployment-center/), [SDK MCP chính thức](https://py.sdk.modelcontextprotocol.io/), [client](https://py.sdk.modelcontextprotocol.io/client/), [transport](https://py.sdk.modelcontextprotocol.io/client/transports/). Version trong báo cáo là bản đã chạy, không phải lời hứa mọi phiên bản sau đều giống.

## Giới hạn còn lại

Chưa đo chất lượng model, pipeline trích xuất GraphRAG thật, OAuth/TLS hoặc multi-user identity MCP từ xa. Render kiểm trên Chrome/Windows và viewport mobile giả lập, chưa trên thiết bị iOS/Safari thật. Hoạt ảnh xác nhận một flow chuyển động mỗi bài, không phải kiểm từng edge ở mọi trình duyệt.23 ID cũ chưa được migrate và không có seed/deploy trong đợt này. Server tạm được dừng sau kiểm; dữ liệu sử dụng là giả.


## Kiểm cuối và dọn tiến trình

`npm run validate` và `npm run content:check`:đạt.7/7 unittest và145/145 kiểm tra offline cũ tiếp tục đạt;`git diff --check` không có lỗi whitespace.18/18 file deck/question có SHA-256 giống trước đợt này;324 front chuẩn hóa không trùng, không có thay đổi ID thẻ/câu hỏi mới.30/30 source hash của ảnh/đo render khớp YAML hiện tại.

Neo4j, MCP HTTP và Vite tạm đã dừng; ba port17687/17881/4178 không còn listener sau kiểm. Không seed/migrate/deploy. [Kết quả kiểm cuối](practice/runtime-evidence/final-checks.json).
