# Review 46 thẻ tool, agent và MCP

Đã đọc từng thẻ trong `ai-agents-mcp-graph`, sửa back và thêm/sửa example.
Giữ front, deck, thứ tự, reading, tags và ID. Sau lô này đã review 255/324 thẻ,
còn 69: B6 `ai-career-llmops` 44 và graph tùy chọn 25. Chưa nghiệm thu toàn track,
hết trùng ý hoặc giải quyết 23 trường hợp migration cũ và các stem/front chờ duyệt.

## Sửa kiến thức chính

- Client tool là đề xuất cần được kiểm trước khi chạy; server tool có hợp đồng khác.
  Strict tool use có phạm vi API/model/schema được hỗ trợ, không chứng minh giá trị đúng,
  có quyền, tool thành công hoặc tác dụng phụ an toàn.
- `tool_choice` ép gọi tool chỉ dùng khi model/cấu hình hỗ trợ. Không tự sửa stem Q4
  đang chờ duyệt. `tool_use_id` dùng tương quan kết quả, không tự là khóa idempotency.
  Ghép kết quả theo ID khi hoàn thành khác thứ tự.
- Agent loop phân biệt success, hết budget, từ chối và lỗi. Model hết tool call chưa là
  đầu ra đạt yêu cầu. Mỗi bộ đếm phải rõ đơn vị; worker chia sẻ ngân sách có reservation
  trước dispatch, không mỗi worker tự nhận toàn bộ quota.
- Bỏ khẳng định ReAct là nền tảng hầu hết agent và plan-and-execute luôn dễ kiểm soát
  nhưng kém linh hoạt hơn. Giữ khái niệm, điều kiện chọn và ví dụ ngắn; không yêu cầu
  công khai suy luận nội bộ.
- Context, scratchpad, tóm tắt, checkpoint và long-term memory có vai trò khác nhau.
  Tóm tắt mất mát không là bằng chứng giao dịch hoặc nguồn quyền. Checkpoint riêng lẻ
  không ngăn lặp external effect; cần idempotency/transaction và kiểm version, quyền khi resume.
- MCP gắn revision `2026-07-28`: metadata từng request; không dùng initialize handshake
  của revision cũ làm mô tả duy nhất. HTTP hiện không có GET stream/protocol session cũ.
  Stateless protocol không cấm business state bền.
- Resource có thể động, tool có thể chỉ đọc. Chọn theo giao diện URI/context so với hành động,
  không phân loại chỉ bằng tĩnh/động. Model/user/application-controlled là hướng tương tác,
  không tự là quyền hay bắt buộc một UI duy nhất.
- Phân biệt Anthropic `input_schema`/`is_error` với MCP `inputSchema`/`isError`.
  Error policy không retry vô hạn; che lỗi nhạy cảm. Auth HTTP phải phân biệt issuer,
  audience, scope và thời hạn. Không tự sửa stem Q13 còn chờ duyệt.
- Origin check khác authentication; `readOnlyHint` khác quyền; audit log cần tránh lưu token
  hoặc toàn bộ payload nhạy cảm. Container/context riêng không tự chứng minh sandbox an toàn.

## Review từng thẻ

| Deck / thẻ | Front | Nhận xét nội dung cũ / sửa | Trường đổi |
|---|---|---|---|
| ai-agents-mcp-graph / 1 | Function calling (tool calling) | Sửa ngầm định mọi đầu vào luôn khớp schema và mọi tool đều do client chạy; thêm ranh giới đề xuất/ủy quyền/thực thi. | back, example |
| ai-agents-mcp-graph / 2 | input_schema của tool | Giữ định nghĩa, thêm required khác optional, phân biệt API Anthropic/MCP và schema với quyền nghiệp vụ. | back, example |
| ai-agents-mcp-graph / 3 | stop_reason tool_use | Bản cũ đúng ở client tool nhưng thiếu state machine; bổ sung không coi response nào cũng hoàn chỉnh hoặc thành công. | back, example |
| ai-agents-mcp-graph / 4 | tool_result và tool_use_id | Bổ sung role/message, completion khác thứ tự và tách correlation khỏi exactly-once/authorization. | back, example |
| ai-agents-mcp-graph / 5 | tool_choice | Sửa thiếu điều kiện tương thích của bản cũ; cùng vấn đề đã ghi ở Q4 nhưng thẻ giữ nguyên front/ID và không tự sửa stem đang chờ. | back, example |
| ai-agents-mcp-graph / 6 | Parallel tool calls | Bỏ ngầm định model chỉ sinh batch độc lập; thêm admission/budget, correlation và phụ thuộc tác dụng phụ. | back, example |
| ai-agents-mcp-graph / 7 | Tool error (is_error) | Sửa lời hứa model sửa/thử lại, thêm loại lỗi và giới hạn retry; phân biệt is_error với isError của MCP. | back, example |
| ai-agents-mcp-graph / 8 | Strict tool use | Sửa 'luôn khớp chính xác' thiếu điều kiện và giới hạn guarantee; không biến kiểm JSON Schema cục bộ thành kiểm constrained decoding thật. | back, example |
| ai-agents-mcp-graph / 9 | AI agent | Bỏ đối lập quá cứng agent/workflow; thêm mức tự chủ, quyền và tiêu chí nghiệm thu. | back, example |
| ai-agents-mcp-graph / 10 | Workflow vs agent | Giữ nguyên tắc đơn giản trước, bỏ hứa workflow luôn rẻ/dễ đoán hơn và cho ví dụ hybrid. | back, example |
| ai-agents-mcp-graph / 11 | ReAct | Bỏ khẳng định không có bằng chứng 'nền tảng hầu hết agent loop'; không yêu cầu lộ chain-of-thought. | back, example |
| ai-agents-mcp-graph / 12 | Agent loop | Sửa bản cũ kết thúc ở model không gọi tool thành điều kiện dừng có phân loại và nghiệm thu đầu ra. | back, example |
| ai-agents-mcp-graph / 13 | Stop condition và budget | Bổ sung bộ đếm đúng đơn vị và reservation nguyên tử, tránh mỗi worker tự có cả budget. | back, example |
| ai-agents-mcp-graph / 14 | Plan-and-execute | Bỏ so sánh tuyệt đối với ReAct, thêm quyền hiện hành và replan theo observation. | back, example |
| ai-agents-mcp-graph / 15 | Context window là bộ nhớ làm việc | Sửa khẳng định mọi memory chỉ là app tự chèn prompt; thừa nhận provider-managed state, phân biệt context với durable memory và weights. | back, example |
| ai-agents-mcp-graph / 16 | Scratchpad | Bổ sung phân biệt ghi nháp với durable state và tránh yêu cầu ghi suy luận nội bộ/secret. | back, example |
| ai-agents-mcp-graph / 17 | Conversation summarisation | Bỏ ngầm định luôn giữ gần nhất là chiến lược bắt buộc; thêm lossiness và authority/state độc lập. | back, example |
| ai-agents-mcp-graph / 18 | Task state / checkpoint | Bổ sung crash window, version/CAS và không suy checkpoint một mình bảo đảm replay không lặp tác dụng phụ. | back, example |
| ai-agents-mcp-graph / 19 | Long-term memory của agent | Giữ ý bền qua phiên, thêm quyền/vòng đời và không áp taxonomy thành chuẩn bắt buộc. | back, example |
| ai-agents-mcp-graph / 20 | Memory poisoning | Bổ sung biên ghi và biên đọc; sửa ngầm định có nguồn/khả năng xóa là đủ ngăn poisoning. | back, example |
| ai-agents-mcp-graph / 21 | MCP (Model Context Protocol) | Giữ định nghĩa, bỏ hàm ý giao thức tự giải xong toàn bộ bài toán N×M và thêm trách nhiệm của ứng dụng. | back, example |
| ai-agents-mcp-graph / 22 | MCP host, client, server | Giữ vai trò kiến trúc, tránh đồng nhất kết nối với protocol session trong revision stateless và nhấn biên credential. | back, example |
| ai-agents-mcp-graph / 23 | MCP tools | Bổ sung distinction interaction model với quyền và không nói giao thức bắt buộc mọi tool chỉ do model gọi. | back, example |
| ai-agents-mcp-graph / 24 | MCP resources | Giữ primitive/URI, thêm dữ liệu động, quyền và phân biệt đọc resource với tự động gắn vào prompt. | back, example |
| ai-agents-mcp-graph / 25 | MCP prompts | Thêm phương thức thực và ranh giới authority; không coi lựa chọn prompt là consent cho mọi hành động sau đó. | back, example |
| ai-agents-mcp-graph / 26 | MCP dùng JSON-RPC 2.0 | Bản cũ đúng; bổ sung scope ID và metadata version, không đồng nhất nhiều loại correlation token. | back, example |
| ai-agents-mcp-graph / 27 | Transport stdio | Giữ framing/log, thêm subprocess là ranh giới quyền thật, không hứa transport local tự an toàn. | back, example |
| ai-agents-mcp-graph / 28 | Transport Streamable HTTP | Sửa thiếu khác biệt GET/session giữa các revision; giữ SSE là framing không ngầm hứa delivery exactly-once. | back, example |
| ai-agents-mcp-graph / 29 | MCP spec 2026-07-28 stateless | Làm rõ phạm vi stateless và khác business state; front đã gắn revision nên giữ ID, không suy mọi spec tương lai đều giống. | back, example |
| ai-agents-mcp-graph / 30 | server/discover | Giữ yêu cầu MUST/MAY theo revision, bổ sung lỗi version và discovery không là authorization. | back, example |
| ai-agents-mcp-graph / 31 | Origin validation (DNS rebinding) | Sửa thiếu điều kiện header hiện diện và không hứa bind127.0.0.1 một mình chống mọi rebinding hoặc là xác thực. | back, example |
| ai-agents-mcp-graph / 32 | MCP authorization (OAuth 2.1) | Thêm điều kiện auth HTTP, issuer khác audience, scope/expiry và token pass-through; không áp OAuth bắt buộc cho mọi stdio server. | back, example |
| ai-agents-mcp-graph / 33 | Tool annotations | Bản cũ đúng, thêm phản ví dụ không biến annotation thành enforcement hoặc exemption. | back, example |
| ai-agents-mcp-graph / 34 | Tool execution error trong MCP | Làm rõ input validation có thể là execution error, unknown tool thuộc protocol theo spec; SDK2.3.0 quan sát khác nên không nhận conformance toàn bộ. | back, example |
| ai-agents-mcp-graph / 35 | MCP server cho data warehouse | Thêm các ràng buộc thực thi ngoài read-only/limit; dùng bài SQL B4 thay viết lại khái niệm grain/NULL. | back, example |
| ai-agents-mcp-graph / 36 | Tool hay resource? | Sửa phân loại sai do resource phải ổn định và tool phải có tác dụng phụ; giữ mục tiêu phân biệt hai giao diện. | back, example |
| ai-agents-mcp-graph / 37 | Orchestrator-worker | Thêm chất lượng hợp nhất và shared budget/quyền, không mặc định context riêng là cô lập bảo mật. | back, example |
| ai-agents-mcp-graph / 38 | Handoff giữa agent | Bỏ giới hạn handoff chỉ là hội thoại với người dùng; thêm phạm vi dữ liệu/quyền và phân biệt delegation. | back, example |
| ai-agents-mcp-graph / 39 | Khi KHÔNG nên dùng multi-agent | Giữ lời khuyên, bỏ suy chi phí phối hợp chắc chắn luôn lớn hơn lợi ích khi chưa đo. | back, example |
| ai-agents-mcp-graph / 40 | Excessive Agency (LLM06:2025) | Giữ mã OWASP gắn năm, thêm tác động và giới hạn human review; không tự đổi taxonomy khi chưa kiểm phiên bản khác. | back, example |
| ai-agents-mcp-graph / 41 | Improper Output Handling (LLM05:2025) | Bổ sung contextual handling khác nhau theo sink; giữ đầu ra model là input không tin cậy, không viết lại chapter an toàn B4. | back, example |
| ai-agents-mcp-graph / 42 | Sandbox cho agent | Sửa cách hiểu dùng container/VM và khôngsecret là mặc định; thêm cấu hình và kiểm threat model, không nhận đã kiểm sandbox thật. | back, example |
| ai-agents-mcp-graph / 43 | Audit log cho agent | Sửa yêu cầu ghi mọi tham số/kết quả có thể làm lộ secret; tách audit khỏi ledger idempotency và phép đo chi phí. | back, example |
| ai-agents-mcp-graph / 44 | Text-to-SQL | Giữ thẻ giới thiệu ứng dụng, liên kết kiến thức B4, không đồng nhất read-only với an toàn hay execution-pass với correctness. | back, example |
| ai-agents-mcp-graph / 45 | Schema linking | Bổ sung ánh xạ/ngữ nghĩa/quan hệ/quyền thay chỉ chọn cột để prompt nhỏ; không hứa nhỏ hơn luôn tốt. | back, example |
| ai-agents-mcp-graph / 46 | Execution accuracy | Sửa định nghĩa thiếu tỷ lệ/mẫu số và phân biệt execution success; tái dùng quy tắc so kết quả B4, không bỏ hàng trùng. | back, example |

## Kiểm thực hành

[Native receipt](practice/runtime-evidence/b5-card-review/native-references.json) gồm 13 nhóm:

- [MCP thật](practice/runtime-evidence/b5-card-review/mcp-real.json): SDK 2.3.0,
  protocol `2026-07-28`, 13 kiểm stdio subprocess và 13 kiểm HTTP loopback.
  Có tools/list/call, SQLite tool, resource đọc schema, prompt có tham số, lỗi đầu vào,
  chặn đọc nguồn tenant khác và thao tác ghi. Không dùng model hoặc OAuth issuer thật.
- [Sáu kiểm HTTP wire](practice/runtime-evidence/b5-card-review/mcp-wire.json):
  server/discover và tools/list trả 200; Origin sai 403; version sai trả 400/code -32022;
  GET cũ trả 405. Unknown tool trả HTTP 200 cùng `result.isError=true` ở SDK hiện dùng.
  Spec lại xếp unknown tool vào protocol error. Đây là sai khác quan sát được,
  **không nhận conformance toàn bộ MCP**. Các server private được dừng sau kiểm.
- [Reference agent](practice/runtime-evidence/b5-card-review/bound-agent-replay.json):
  chạy 20 ca replay bound với implementation thật của bài thực hành. Response giả được gắn
  với request; kiểm điều phối và đường lỗi, không đo chất lượng model. Restart trong reference
  là bỏ/nạp lại memory trong process; không gán cho nó bằng chứng crash process thật phía dưới.
- Async task hoàn thành B trước A; ghép theo ID trả đúng kết quả, ghép theo vị trí sai.
  JSON Schema validator nhận transfer sai người nhận nhưng đúng schema và chặn amount sai kiểu;
  đây không phải constrained decoding của nhà cung cấp.
- Process con thật `os._exit(17)` trước commit để lại 0 effect/ledger; `os._exit(18)` sau commit
  để lại 1 effect/ledger nhưng chưa có checkpoint. Retry đọc ledger và hoàn thiện checkpoint,
  vẫn 1 effect. Hai lần process thoát sau commit không có ledger cho 2 effect.
  Đây là SQLite cục bộ, effect và ledger chung transaction, không là power-loss hoặc
  exactly-once cho email/payment từ xa.
- Mười connection tranh quota sáu, đúng sáu được cấp lượt. CAS nhận writer đầu, chặn writer
  dùng version cũ, rồi reload/merge. Các ví dụ state/gate/annotation là fixture riêng,
  không audit policy ứng dụng production.
- Giữ receipt idempotency cũ bất biến và bind hash/reference: 16 lần thử cùng payload tạo
  1 effect, payload khác bị từ chối. Đây là bằng chứng lịch sử được tái dùng, không tính
  thành lượt chạy mới.
- Execution accuracy minh họa 1/3 ca đúng trên mẫu số đã công bố; query chạy thành công
  nhưng tổng sai không được tính đúng. Không phải số đo text-to-SQL model thật.

## Render và tính toàn vẹn

[Check/render](practice/runtime-evidence/b5-card-review/check.json) chạy React Deck/Review thật,
46 thẻ × desktop/mobile/dark = 138 lượt lật, 276 mặt và 3 lượt danh sách.
Fixture API chặn write; không nạp D1 hoặc ghi lịch FSRS. Kiểm front/back/example,
lỗi trang và overflow ngang, không chứng minh không che nút ở mọi vị trí cuộn.
[Ghi chú chat bubble](card-render-ui-notes.md) vẫn còn, chưa sửa app.

Giữ 324 ID thẻ/350 ID câu, 87 nguồn giảng khác không đổi.
`npm run validate` và `npm run content:check` exit 0, log/hash trong receipt.
Tổng B1–B5: 765 lượt lật, 1.530 mặt và 24 lượt danh sách.
[Audit nguồn hiện hành](practice/runtime-evidence/content-review-current-audit.json)
phát lại từng overlay trên manifest câu hỏi cũ; không ghi lại các receipt lịch sử.

43 thẻ trước đây chưa có example. Helper cũ chỉ liệt kê key có sẵn trong old card nên thiếu
`example` trong metadata trường đổi. Đã sửa metadata trước kiểm UI, bảo toàn source và baseline,
và sửa helper cho lô sau. [Amendment](practice/runtime-evidence/b5-card-review/field-metadata-amendment.json)
có hash helper trước sửa và before/after của metadata; không sửa receipt các lô trước.

## Đối chiếu ý gần nhau và việc còn lại

| Cặp/nhóm | Quyết định sau review lô này |
|---|---|
| Function calling / MCP tools | Giữ: giao diện model-provider/client execution khác primitive tích hợp server MCP. |
| AI agent / Workflow vs agent / Agent loop | Giữ: vai trò và quyền, quyết định chọn kiến trúc, và state machine runtime là ba đầu ra học khác nhau. Bỏ phần lặp so sánh workflow trong thẻ AI agent. |
| Context window / Context window là bộ nhớ làm việc / Long-term memory | Giữ: ngân sách request, phạm vi thông tin trong lần xử lý, và lưu/truy xuất qua phiên khác nhau. Không đồng nhất context budget với persistence. |
| Scratchpad / Conversation summarisation / Task state | Giữ: note đề xuất, nén thông tin, và state có version phục hồi. Không dùng hai mục đầu thay ledger/checkpoint. |
| Attempt budget (B2) / Stop condition và budget | Giữ: giới hạn số lần thử của tác vụ khác điều kiện dừng nhiều chiều cùng reservation khi chạy song song. |
| Schema validation / Strict tool use / input_schema | Giữ: phép kiểm, cơ chế constrained generation theo provider, và định nghĩa giao diện có tên trường cụ thể. Không lặp một lời hứa schema-pass là đủ. |
| Server-side authorization / MCP authorization | Giữ: quyền nghiệp vụ hiện hành khác giao thức OAuth HTTP, discovery và token validation. |
| MCP resources / Tool hay resource? | Giữ: API/URI/capability khác quyết định chọn primitive cho dữ liệu động hay thao tác chỉ đọc. |
| Stop reason / Tool error / MCP execution error | Giữ: state API provider, kết quả client tool và lớp lỗi JSON-RPC/MCP có vai trò khác nhau. |
| Text-to-SQL / B4 SQL cards | Giữ thẻ giới thiệu ứng dụng; chi tiết grain/NULL/fanout/oracle vẫn dùng B4, không tạo thêm bài giảng trùng. |

Không đổi front mới trong lô B5, không xóa/gộp thẻ hoặc đổi ID ngầm. Audit semantic toàn track
và các nhóm nghi trùng đã ghi trước đó chưa hoàn tất/chưa được duyệt. Tên ID deck giữ để bảo vệ
lịch sử; description cũ vẫn nhắc graph dù thẻ graph đã tách sang phần tùy chọn trong curriculum
đang review. Chỉnh description là việc metadata riêng, chưa làm trong lô chỉ back/example này.

## Nguồn đối chiếu

Kiểm ngày 2026-12-04, phân biệt khả năng tài liệu và khả năng thực thi đã đo:

- [Anthropic define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools),
  [strict tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use),
  [handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls),
  [parallel tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use).
  Không gọi API Anthropic trong lượt kiểm này.
- [MCP versioning](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning),
  [transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports),
  [HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http),
  [tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools),
  [authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization).
  HTTP wire kiểm subset, không có OAuth/PKCE end-to-end hoặc toàn bộ cancellation/framing.
- [OWASP Excessive Agency 2025](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)
  và [Improper Output Handling 2025](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/).
  Giữ mã taxonomy có năm trong front, không nói đây là phân loại bất biến.

Không sửa app, không seed/deploy lô B5, không đánh giá năng lực thực tế của người học.
