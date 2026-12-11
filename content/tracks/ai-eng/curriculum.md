# AI Engineer: sáu bậc ứng dụng LLM

Cập nhật mới nhất: đã bổ sung ba mô-đun ledger/component/fold feasibility vàphần SQL tối thiểu trước ví dụ ledger.
[Map11](question-draft-assessment-map-11.md) hiện74 hàng đề nghị,tất cả reading/heading/lesson đứng trước checkpoint
đã được đối chiếu;chưa áp dụng câu hoặc cưỡng chế runtime. Ba hàng graph vẫn tùy chọn. Tổng38 kernel target mới
gồm3 đã viết vàdạy,35 chưa viết. Quỹ thời gian formal path chưa nghiệm thu;metadata đọc cộng55 phút vàthực hành
mới dự toán60–95 phút được ghi tách trong [review](kernel-foundations-prerequisite-review-01.md).
Các ghi chú Map09/thiếu bài chuẩn bị bên dưới giữ làm lịch sử.

Tiếp nối: [ba nháp nền tảng](question-kernel-replacement-drafts-01.md) đã có bài toán cụ thể vànative oracle.
Cần bổ sung ví dụ ledger vào `http-api-failures`,component vàfold feasibility vào `baseline-and-metrics`
trước các mốc `python-api-checkpoint`/`ml-evaluation-checkpoint`. Tổng74 nháp đã viết,35 target còn chưa viết;
không đưa chúng vào bài test thật trước khi dạy vàduyệtID. Map09 vẫn71 hàng,là việc cần cập nhật sau bước bài chuẩn bị.

Mới nhất: [Graph08](question-projected-kernel-review-08.md) và [scope01](question-projected-scope-review-01.md)
đã hoàn tất profile350 câu vàchốt các scope links đang mở. Có71 nháp đầy đủ và38 target mới cần thiết kế bài thay,
chưa áp dụng. Graph vẫn tùy chọn,không thêm vào điều kiện qua bậc bắt buộc. Các hướng graph traversal,edge rewiring,
lineage,transaction retry vàedge tuple metrics phải cóinput/oracle cụ thể;SQLite affinity vàJSONSchema oneOf cần
bài chuẩn bị trước khi kiểm tra. Map09 vẫn chỉ phản ánh71 nháp,cần bổ sung sau khi38 target có đề thực sự.
Thời lượng path/mốc học chưa được coi hoàn tất chỉ từ số profile hoặc số đề xuất. Các ghi chú bên dưới là lịch sử.

Mới nhất: [kernel Agents06](question-projected-kernel-review-06.md) thêm5 target cầninput/oracle riêng,
khônglặp rolebackend/contextstate/quotatổng. Các hướng provenance trace,crash-recoveryartifact,parameterrepairpolicy
vàreservationquota phải đối chiếu LLMOps/Graph trước viết. Map09 vẫn71 proposal,chưa có hàng cho17 target mới.
MCPgiữ điều kiệnrevision/API hỗtrợ vàphân biệtcurrent2026-07-28 vớihandshakelegacy;đợtnàychỉreview,chưa rerunconformance.

Mới nhất: [kernel Safety05](question-projected-kernel-review-05.md) thêm một target objectauthorization cầnpolicyfixture
khácnguyêntắc backendfilter củaRAG6. Chưa viết câu/bài mới;Map09 vẫn71 proposal,khôngcóhàng cho12 target mới.
SQL32 vàSafety6 giữriêng với prerequisite chung vềsink:audience/access khác thờiđiểm minimize/redact.

Mới nhất: [kernel SQL04](question-projected-kernel-review-04.md) thêm3 target cần mục tiêu kiểm cụthể:
đọcqueryplan,tenant-policy/aggregatefixture vàresultbagmultiplicity. Chưa viết câu/bài mới hoặc sửaID;
cần đối chiếu cácbank còn lại. Map09 vẫn71 proposal,chưa có hàng cho11 target mới.

Mới nhất: [kernel RAG03](question-projected-kernel-review-03.md) thêm4 target cần mục tiêu kiểm khác,
chưa viết câu hoặc bài chuẩn bị mới. Các hướng attack-trace/tombstone-order/conditional-support/source-recall
cần đối chiếu các bank còn lại trước khi bổ sung;Map09 vẫn chỉ71 đề đã viết,không tự thêm8 target mới.

Mới nhất: [kernel LLM02](question-projected-kernel-review-02.md) thêm một target temperature trùng,
chưa viết đề thay. Mục tiêu nucleus/cumulative mass cần đối chiếu toàn bank trước khi viết hoặc thêm bài chuẩn bị.
LLM34 manifest scope cần đọc cùng LLMOps;Map09 vẫn71 proposal,chưa áp dụng vàkhông có hàng cho4 target mới.

Mới nhất: [review kỹ năng foundations](question-projected-kernel-review-01.md) có thêm3 target trùng chưa viết đề thay.
Mục tiêu có thể bổ sung là state transition idempotency,duplicate-component split vàkhả thi group-CV;
cần đối chiếu toàn bank trước khi viết/dạy,không coi các mục tiêu này đã có prerequisite hoặc đã được duyệt.
Map09 vẫn chỉ71 đề đã viết,không có thêm hàng cho3 target mới.

Mới nhất: [năm module safety07](cross-bank-safety-prerequisite-review-07.md) đã bổ sung vàkiểm thực hành.
Map09 đủ71 đề xuất,catalog15 đủ42 target thêm có nháp/prerequisite;chưa áp dụng câu thay.
Injection85 phút đọc/3 lượt,SQL95 phút/4 lượt;practice mới95–150 phút tách riêng,khung giờ path vẫn chưa đối soát.
HTTP module cần http-json-api,SQL cần sql-preparation;map ghi section trước safety-ethics-checkpoint.
Phần thiếu chuẩn bị của safety07 ở các đoạn trước là lịch sử. Toàn track chưa nghiệm thu.

Mới nhất: [safety07](question-cross-bank-drafts-07.md) đủ năm target cuối của ledger cross-bank42,
tổng71 đề xuất chưa áp dụng. Cần chuẩn bị thêm5 module ở injection-boundaries/sqlite-ticket-lab
trước safety-ethics-checkpoint;Map08 mới66 nháp trước. Không coi file prerequisite đã tồn tại là chủ đề đã dạy.
Thời lượng bậc vàruntime chapter filter vẫn chưa hoàn tất;full track chưa nghiệm thu.

Mới nhất: [sáu module chuẩn bị safety06](cross-bank-safety-prerequisite-review-06.md) đã bổ sung vào hai bài,
6 block/55 ca biên/6 transfer và12 presentation Library đạt.Map08 có66/66 đề xuất,còn5 target safety chưa có đề.
Đọc PII110 phút vàrubric90 phút,chia module20–30 phút;practice mới90–140 phút tách riêng.
B4 học section dữ liệu/metric sau SQL vàbaseline;B6 giữ section judge/approval theo prerequisite riêng.
Chưa sửa giờ path toàn bậc hoặc áp dụng câu thay;ghi chú chưa dạy của đợt trước là lịch sử.

Mới nhất: [safety06](question-cross-bank-drafts-06.md) có sáu đề mới, tổng66 proposal chưa áp dụng;
còn5 target safety chưa có đề. Sáu chủ đề này cần bài chuẩn bị trước safety-ethics-checkpoint,
đặc biệt SQL JOIN/NOT EXISTS,precision và zero-failure bound. Map07 vẫn chỉ60 nháp trước.
Chưa điều chỉnh giờ học khi chưa viết/review bài chuẩn bị; không dùng bài test trước khi dạy.

Mới nhất: [bốn chủ đề ops05 còn lại](cross-bank-ops-remaining-prerequisite-review-05.md) đã có phần chuẩn bị,
map07 hiện60/60 proposal,chưa áp dụng.Còn11 target safety chưa có đề đầy đủ;khung giờ vẫn chưa hiệu chỉnh toàn bộ.
Bốn bài mới tăng80 phút đọc,practice70–120 phút tách riêng,các section nâng cao chỉ định sau prerequisite phù hợp.

Mới nhất: [hai bài B6 core](cross-bank-ops-core-prerequisite-review-05.md) đã dạy4/8 chủ đề ops05,map06 hiện56/60 nháp.
Reading tăng60 phút,practice55–90 phút tách riêng,còn4 ops thiếu chuẩn bị và11 safety target chưa có đề.
Khung giờ bậc dưới đây chưa hiệu chỉnh đầy đủ;không coi các số thiết kế cũ là bằng chứng bài dài gói gọn trong25 phút.

Trạng thái đề mới nhất: [lô LLMOps05](question-cross-bank-drafts-05.md) nâng tổng nháp lên60,chưa áp dụng;
8 nháp mới còn cần bài chuẩn bị,map05 vẫn52 hàng.Chưa hiệu chỉnh bảng giờ theo mọi bổ sung/đề/thẻ.

Trạng thái hiện hành: [phần chuẩn bị lô agent/MCP04](cross-bank-agent-prerequisite-review-04.md) đã được dạy/kiểm;
tổng52 proposal chưa áp dụng đã có [map05](question-draft-assessment-map-05.md),không phải map toàn350 câu.
Reading ba bàiB5 tăng110 phút,practice95–160 phút là ước lượng tách riêng.Bảng giờ dưới đây chưa được hiệu chỉnh
theo mọi phần bổ sung/đề/thẻ,chưa nghiệm thu độ khớp B5 hoặc66 lesson. Các đoạn map04 phía dưới là lịch sử trước lô B5 mới.

Cập nhật review: [tiến độ hiện hành](review-progress.md), [SQL prerequisite lô02](cross-bank-sql-prerequisite-review-02.md)
và [RAG/LLM prerequisite lô03](cross-bank-rag-prerequisite-review-03.md) ghi source/bằng chứng mới hơn kế hoạch dưới đây.
Bảng giờ focus vẫn là ước lượng thiết kế; các bài đã mở rộng giờ đọc và có practice tách riêng, chưa hiệu chỉnh
tổng B2/B3/B4 sau mọi quyết định đề/thẻ.47 đề nháp chưa áp dụng,map04 chưa thay mapping toàn350 câu hoặc bộ lọc
chapter runtime. Ba bài của lô RAG/LLM tăng57 phút đọc;practice75–125 phút là ước lượng bổ sung, không tự cộng
hai lần vào tổng giờ dưới đây hoặc nhận mọi bài nằm gọn trong lesson25 phút. Chưa nghiệm thu toàn track.

Trục: Python thuần + SDK mỏng; thực hành local/free tier. ML chỉ đủ dùng, không huấn luyện từ đầu. Framework chỉ nhắc tên. Giải thích tiếng Việt và ví dụ tự viết. Graph/Cypher tùy chọn, Text-to-SQL bắt buộc.

|Bậc|Chapter / lesson|Giờ học|Giờ thực hành|Năng lực kiểm được|
|---|---|---|---|---|
|B1|2 /11|4h35|4|API có lỗi rõ; JSON sạch ≥27/30; split không trùng nhóm; baseline có metric|
|B2|2 /11|4h35|5|Offline chấm 20/20 fixture, retry có giới hạn; live tự chọn đúng ≥16/20|
|B3|2 /11|4h35|8|Offline hit@5 ≥16/20, chấm 25/25, cập nhật/xóa/ACL; live đúng kèm nguồn ≥16/20, từ chối ≥4/5|
|B4|2 /11|4h35|8|Offline chấm SQL 20/20, chặn ghi 10/10, safety 20/20; live SQL ≥16/20|
|B5|2 /11|4h35|10|Offline replay 20/20, ≤6 attempt tool, 5/5 ca lỗi; live tác vụ đúng ≥16/20|
|B6|2 /11|4h35|10|Offline ≥50 ca chấm đúng, trace 20/20, regression/rollback; live ≥80%/≥50 ca và safety|
|Tùy chọn|1 /5|2h05|3|5 Cypher query đúng và so 10 câu graph/vector|

Tổng bắt buộc 66 lesson ×25 phút =27h30, ngoài ra 45 giờ thực hành. Tùy chọn 5 lesson và 3 giờ thực hành không tính qua bậc. Test mốc bậc nằm trong 45 giờ thực hành; phiên mốc 25 phút dành cho chuẩn bị, không hứa làm trọn test 45 phút trong phiên 25 phút. Giờ là ước lượng, không phải cam kết thời gian đạt nghề.

## Bảo toàn và bổ sung

Giữ 18 lesson, 18 learn và 7 library ban đầu; giữ stem/ID 86 câu hỏi. Thêm 53 path lesson (34 học,13 checkpoint,6 dự án),166 thẻ mới sau bỏ 9 bản trùng,264 câu,19 library,12 learn. Tổng sau review bài giảng: 71 lesson,324 thẻ/10 deck,350 câu,38 library (27 trước review +11 bài chuyên đề),30 learn. Mỗi chapter 4 lesson học rồi checkpoint; mốc bậc nằm sau chapter thứ hai.

Các bài tổng quan cũ quá dài được rút phần trùng và liên kết sang bài chuyên đề; 20 câu phỏng vấn vẫn giữ đủ câu, rút gợi ý. Không viết đè library data-eng.

## Đánh giá và giới hạn app

Xem assessment-map.md để chọn câu thủ công. App chưa áp bộ lọc chapter/bậc/difficulty, thời gian/pass mark từng mốc hoặc loại chapter tùy chọn khỏi Today. Domain graph có weight 0 trong cấu hình seed để mock 30 câu đủ pool bắt buộc không chọn graph; không chỉnh cấu hình qua form nếu form đổi weight 0 thành giá trị khác. Pool thiếu hoặc count tùy chỉnh lớn có thể kéo câu graph qua fallback hiện tại; không dùng điều đó để chứng minh đạt bậc.

Không có API/schema mới. Tự động hóa mốc, optional và lifecycle SRS là thay đổi code riêng; phần triển khai lần này là nội dung cùng bảng biên tập. Seed/migration không chạy; xem card-migration-map.md trước khi nạp DB đã có lịch sử.

## Tái dùng data engineering

B3: rag-pipeline; B4: text-to-sql, semantic-layer, privacy-and-pii-protection; B3/B4: access-control-rbac-rls-cls. Liên kết từ guide/resources đến bài có sẵn. Concept dùng lại ai/rag,ai/embeddings,ai/vector-search,ai/text-to-sql,ai/agents,ai/llmops,data/semantic-layer,security/access-control. Các concept mới mô tả ý dùng chung, không sao chép bài giảng.

## Điều kiện thực hành

Chỉ cần Python căn bản trước B1. Pydantic chuẩn bị ở B2 trước structured output; SQL chuẩn bị ở B4 trước tool; Cypher học trong chapter tùy chọn. Bậc sau cần đạt mốc bậc trước. Mock/replay dùng để đạt cổng kỹ thuật offline; khi chưa đo model thật, chỉ cổng chất lượng model ghi chưa đo, không chặn đi tiếp phần kỹ thuật.

## Kiểm chứng

npm run validate; npm run content:check; npm run content:report. Kiểm riêng ID, front toàn track, phân bố difficulty, diagram change, link nội bộ, checkpoint và bản đồ SRS. Không tự seed local vì có thay đổi ID thẻ và cần bảo toàn lịch sử. Danh sách URL, trạng thái HTTP và điểm cần kiểm ở resource-audit.md.

## Ánh xạ nội dung

|Bậc|Chapter|Lesson ID|
|---|---|---|
|1|python-api|python-data, http-json-api, git-env-secrets, error-handling, python-api-checkpoint|
|1|ml-evaluation|ml-workflow-splits, baseline-metrics, leakage-overfitting, evaluation-protocol, ml-evaluation-checkpoint, b1-project-checkpoint|
|2|llm-foundations|llm-how-it-works, attention-intuition, llm-embeddings, pydantic-preparation, llm-foundations-checkpoint|
|2|llm-apps|sdk-client, llm-prompt-structured, llm-eval-baseline, validation-and-abstention, llm-apps-checkpoint, b2-project-checkpoint|
|3|rag|rag-pipeline-lesson, rag-chunk-retrieve, rag-eval-failures, rag-vector-db, rag-checkpoint|
|3|rag-data|document-ingestion, metadata-and-acl, document-freshness, rag-budget-evaluation, rag-data-checkpoint, b3-project-checkpoint|
|4|sql-apps|sql-preparation, semantic-layer-preparation, graph-text-to-sql, sql-execution-evaluation, sql-apps-checkpoint|
|4|safety-ethics|prompt-injection-boundaries, pii-and-data-rights, bias-and-error-analysis, safety-evaluation, safety-ethics-checkpoint, b4-project-checkpoint|
|5|agents-mcp|agent-tool-calling, agent-loop-memory, agent-mcp, mcp-contract-tests, agents-mcp-checkpoint|
|5|workflow-reliability|workflow-first, state-and-recovery, agent-multi-safety, agent-evaluation-budget, workflow-reliability-checkpoint, b5-project-checkpoint|
|6|ops-evaluation|ops-eval, tracing-and-redaction, regression-and-release, drift-and-feedback, ops-evaluation-checkpoint|
|6|ops-portfolio|ops-cost, ops-data-for-ai, local-serving-and-recovery, ops-career, ops-portfolio-checkpoint, b6-project-checkpoint|
|Tùy chọn|graph-optional|cypher-preparation, graph-basics, graph-graphrag, graph-versus-vector, graph-optional-checkpoint|

|Loại|Mục|Bậc chính|
|---|---|---|
|learn|agent-loop|Bậc 5|
|learn|agent-memory-state|Bậc 5|
|learn|agent-safety-guardrails|Bậc 4|
|learn|attention-intuition-flow|Bậc 2 · Token, attention và embedding|
|learn|baseline-evaluation-loop|Bậc 1 · Baseline và quy trình đánh giá|
|learn|chunking-and-retrieval|Bậc 3|
|learn|document-update-flow|Bậc 3 · Vòng đời tài liệu và quyền|
|learn|embeddings-vector-search|Bậc 2|
|learn|function-calling|Bậc 5|
|learn|graphrag|Tùy chọn · Graph và Cypher|
|learn|grouped-evaluation-split|Bậc 1 · Baseline và quy trình đánh giá|
|learn|http-request-lifecycle|Bậc 1 · Python, HTTP và dữ liệu|
|learn|injection-trust-boundaries|Bậc 4 · An toàn và đạo đức|
|learn|knowledge-graph-basics|Tùy chọn · Graph và Cypher|
|learn|llm-basics|Bậc 2|
|learn|mcp-data-server|Bậc 5|
|learn|mcp-protocol|Bậc 5|
|learn|multi-agent-orchestration|Bậc 5|
|learn|pii-data-lifecycle|Bậc 4 · An toàn và đạo đức|
|learn|prompt-and-structured-output|Bậc 2|
|learn|rag-evaluation|Bậc 3|
|learn|rag-failure-modes|Bậc 3|
|learn|rag-pipeline|Bậc 3|
|learn|release-regression-loop|Bậc 6 · Vận hành và bằng chứng portfolio|
|learn|sql-guarded-execution|Bậc 4 · Text-to-SQL có kiểm soát|
|learn|structured-output-validation|Bậc 2 · Ứng dụng LLM và eval từ đầu|
|learn|text-to-sql|Bậc 4|
|learn|trace-redaction-pipeline|Bậc 6 · Eval, tracing và phát hành|
|learn|vector-db-choices|Bậc 3|
|learn|workflow-crash-recovery|Bậc 5 · Workflow và phục hồi tác vụ|
|decks|ai-agents-mcp-graph|5|
|decks|ai-career-llmops|6 (eval dùng sớm)|
|decks|ai-graph-optional|7 tùy chọn|
|decks|ai-llm-foundations|2|
|decks|ai-llm-rag|3 (embedding dùng ở B2)|
|decks|ai-ml-evaluation|1|
|decks|ai-python-api|1|
|decks|ai-rag-data|3|
|decks|ai-safety-ethics|4|
|decks|ai-text-to-sql|4|
|library|ai-engineer-interview-questions|6|
|library|attention-and-context|b2|
|library|baseline-and-metrics|b1|
|library|cache-cost-worked-example|b6|
|library|career-roadmap-da-de-ai|6|
|library|cypher-worked-example|Tùy chọn|
|library|data-engineering-for-ai|6|
|library|evaluation-rubric-lab|B3 (rubric), B4 (nhóm), B6 (judge)|
|library|git-env-practice|b1|
|library|graph-decision|Tùy chọn|
|library|http-api-failures|b1|
|library|ingestion-acl-freshness|b3|
|library|injection-boundaries|b4|
|library|llmops-evaluation-guardrails|6|
|library|local-serving-lab|b6|
|library|mcp-and-agents-cheatsheet|6|
|library|offline-quality-gates|B2–B6|
|library|pii-rights-bias|b4|
|library|portfolio-answer-lab|b6|
|library|project-b1|b1|
|library|project-b2|b2|
|library|project-b3|b3|
|library|project-b4|b4|
|library|project-b5|b5|
|library|project-b6|b6|
|library|python-data-contracts|b1|
|library|python-for-ai-engineers|6|
|library|release-and-serving|b6|
|library|retrieval-worked-example|b3|
|library|splits-and-leakage|b1|
|library|sql-minimum|b4|
|library|sqlite-ticket-lab|b4|
|library|structured-contracts-eval|b2|
|library|ticket-schema-worked-example|b2|
|library|tool-loop-worked-example|b5|
|library|tracing-redaction|b6|
|library|vector-search-and-rag-cheatsheet|6|
|library|workflow-recovery|b5|

## Kết quả kiểm sau triển khai

- `npm run validate`: đạt (schema seed và concept registry).
- `npm run content:check`: đạt.
- `npm run content:report`: đạt; không có bài trùng nguyên văn hoặc concept không được tham chiếu trong toàn registry ở lần kiểm.
- Audit riêng: giữ đủ ID lesson/câu cũ; 71 lesson,13 checkpoint,6 dự án;324 front duy nhất,10 deck đều25–60 thẻ;350 stem duy nhất và difficulty đúng bảng;26 bài library đều400–900 từ theo đếm khoảng trắng;30 learn có2–4check và mỗi bước thay trạng thái sơ đồ; liên kết library/learn nội bộ tồn tại.
- `assessment-map.md`:19 bộ đề cố định (13chapter,6bậc), ID tồn tại, đủ số câu, không có essay và pool chapter không lấy câu được ánh xạ vào chapter tương lai. Đây là kiểm phạm vi theo bảng biên tập, không chứng minh tuyệt đối mọi tiền đề sư phạm; vẫn cần đọc bài liên quan trước làm đề.
- URL ngoài:15nguồn tài liệu trả HTTP200;2endpoint minh họa không phải resource. Kết quả HTTP chỉ xác minh truy cập, không thay kiểm nội dung.
- Chưa chạy seed/migration hoặc đo chất lượng model thật; các ngưỡng dự án là yêu cầu người học phải chứng minh.

Các thay đổi ứng dụng/chat đã có sẵn trong worktree không thuộc công việc này. Chỉ sửa nội dung ai-eng và đăng ký concept dùng chung.

## Đợt 1 theo reviewer: giới hạn báo cáo bảo toàn ID

Lần chỉnh Đợt 1 giữ nguyên toàn bộ 324 ID thẻ so với trước đợt này; chưa xử lý 23 dòng A/B trong card-migration-map.md và chưa seed. Riêng ba câu hỏi được viết lại stem để sửa đánh giá có ID mới; các phát biểu bảo toàn stem/ID ở báo cáo triển khai trước là kết quả của lần trước, không phải cam kết cho ba câu vừa sửa. Ngân hàng vẫn 350 câu và phân bổ difficulty từng domain không đổi. assessment-map.md và các đề mốc đã thay tham chiếu sang ID mới. DB cũ chưa bị tác động; không giả định seed sẽ tự xóa hàng câu hỏi cũ.

|Câu|ID trước Đợt 1|ID sau Đợt 1|
|---|---|---|
|agents: Sau khi đọc email độc, agent ghi sở thích tiền tệ sai vào bộ nhớ dài hạn. Sang phiên mới, email không còn trong context nhưng sai lệch vẫn tái diễn; xóa cache phản hồi không hết. Nguyên nhân cần kiểm đầu tiên là gì?|s_c1b705873e287cc0|s_f7f40f53f9d3d3af|
|agents: Client MCP chỉ hỗ trợ phiên bản A; server chỉ hỗ trợ phiên bản B và từ chối request do khác hợp đồng lifecycle. Hệ thống cần giữ xác thực và JSON-RPC. Cách xử lý phù hợp nhất là gì?|s_88393603a7914a11|s_3307b3f9cf01b9c5|
|graph: Sau khi đổi cấu hình index GraphRAG, hóa đơn tăng nhưng chỉ có số tiền tổng. Cần làm gì trước để xác định phần chi phí và chọn hướng tối ưu?|s_be07254ebceba6d4|s_b4ea666b821008fa|


## Đợt 2: tuyến offline và chất lượng model thật

Tuyến mặc định B2–B6 là kiểm thử hệ thống offline, đủ đi tiếp khi hoàn thành hồ sơ dự án, bài tự làm và test mốc. Cổng chất lượng model thật tự chọn giữ ngưỡng riêng; chưa chạy thì ghi chưa đo, không cản hoàn thành phần kỹ thuật. Không gọi replay là đánh giá năng lực model. Bộ `practice/` chỉ là tài liệu thực hành Python stdlib, không thay code ứng dụng hoặc tự cập nhật mastery.

Bộ mẫu có 16 tệp dữ liệu + manifest SHA-256, response synthetic do tác giả viết và oracle tách riêng. Request hash bao gồm prompt, context và state; thay đổi phải có response mới. Retrieval lexical và SQL chạy thật; agent có checkpoint trên đĩa và giới hạn tool attempt. B6 đo lại cùng hệ thống, có regression sai cố ý và rollback. Xem [Hai tuyến nghiệm thu](/library/ai-eng/offline-quality-gates) và `practice/README.md` để chạy hoặc thay bằng adapter của người học.

Tất cả số latency ở tuyến này là thời gian replay/logic; API mới 0, usage và chi phí inference N/A. Chưa chạy API/model local, không có benchmark hoặc cam kết free tier. Không seed. Đợt này không sửa deck, câu hỏi, schema hay code app; phương án 23 thẻ vẫn chờ duyệt riêng.

Kiểm chứng đợt 2: bộ tham chiếu đạt 145/145 kiểm tra (B2 20, B3 29, B4 52, B5 20, B6 24); bảy unittest đạt, gồm kiểm request đổi, manifest bị sửa, validator/policy hỏng và phục hồi checkpoint. Đây là 121 kiểm tra pipeline cộng 24 kiểm tra instrumentation/regression, không phải 145 tác vụ model thật. Các bài library thay đổi đều trong 400–900 từ theo đếm khoảng trắng; 13 chapter/71 lesson và liên kết nội bộ hợp lệ. SHA-256 của toàn bộ 18 tệp deck/question giống trước đợt 2, nên không có thay đổi ID thẻ/câu hỏi mới trong đợt này. 23 trường hợp từ đợt triển khai ban đầu vẫn tồn đọng. Chưa kiểm chứng tổng 45 giờ bằng việc làm trọn các dự án như người học.


## Review từng bài và sửa theo bậc — 02/12/2026

Xem [báo cáo từng bài](lecture-review.md): đã đọc 27 library,30 learn,71 guide trước sửa; thêm11 bài chuyên đề với input/output, ví dụ và bài tự kiểm. Viết lại60 bước của12 bài sơ đồ ngắn, bổ sung ví dụ cho18 bài còn lại, sửa52 guide học và13 checkpoint để chỉ đúng artifact. Giữ6 mốc dự án và mọi ID path; ngưỡng đề mốc không đổi. Mục đích là chia nội dung theo kỹ năng, không cắt giải thích để giữ giờ học cũ. Cần đo lại ước lượng27h30/45h trên người học trước kết luận thời lượng thực tế.

Không chấp nhận phương án A tạo thẻ trùng: không khôi phục các bản trùng và không thay deck/ngân hàng câu hỏi trong review này.23 ID từ triển khai ban đầu chưa được xử lý; seed/migration vẫn dừng. Không có thay đổi code app. Gần trùng nghĩa giữa toàn bộ thẻ và review350 câu là phạm vi riêng, chưa được kết luận ở báo cáo bài giảng.

Kiểm chứng sau review:38/38 library trong400–900 từ;30/30 learn và71/71 path có liên kết/ID hợp lệ,9 câu tự kiểm sao lặp đã thay. Ví dụ chạy bằng `practice/check_lecture_examples.py` (thêm `--with-pydantic` khi có Pydanticv2), bộ145 kiểm tra và7 unittest đều đạt;validate/content:check đạt. B1 có30 ca và5 quyết định revision riêng.18 file deck/question không đổi hash so đầu review,0 front trùng chuẩn hóa. Giữ rõ các giới hạn về model thật, MCP/Cypher engine và render ở lecture-review.md.


## Kiểm runtime03/12/2026

Đã chạy Neo4j Community thật15/15 ca và MCP SDK2.3.0/protocol2026-07-28 qua stdio13/13, Streamable HTTP13/13. Frontend thật với YAML cấp riêng đã render206 bước desktop,206 mobile,30 dark cuối bài và kiểm hoạt ảnh30/30 bài; không seed/D1. Sửa16 sơ đồ về bố cục/caption hoặc luồng dữ liệu, giữ ID lesson và không đổi deck/question. Xem [báo cáo cùng ảnh](runtime-check-report.md); không suy model quality, OAuth remote hay Safari thật từ các kiểm này.
