# Review kỹ năng Agents/MCP trong projection71 đề xuất

Đã đọc đủ50 câu Agents/MCP theo stem,options,answer vàexplanation. Ghi **34 quyết định cặp trong bank và12 cross-bank**, nâng tổng lên **270/350 câu có profile**. Còn80 câu LLMOps/Graph chưa có profile trong lượt rà này. Không sửa câu hiện hành, ID hoặc bài giảng; chưa seed/deploy.

Thêm **5 target Agents17/22/26/43/49**, đưa tổng target mới ngoài71 đề đã viết lên **17**. Chưa có nháp thay đầy đủ hoặc proposed ID mới cho các target đó. Thêm một scope link Agents28↔LLM27 về schema quảng bá/runtime enforcement; hiện còn **4 scope links mở**, không tự đếm chúng thành duplicate chắc chắn.

## Năm target và canonical đề nghị

| Target | Giữ canonical | Thao tác đang lặp | Mục tiêu mới cần đối chiếu trước khi viết |
|---|---|---|---|
| Agents17 | RAG14 | Cùng nhận diện indirect injection qua nguồn bên ngoài;đổi wiki sang trang web chưa thêm trace/capability oracle | Cho provenance/role của message qua nhiều bước để phân loại authority thực,khác target RAG20 mới |
| Agents22 | Agents1 | Cùng chọn backend/code ứng dụng thay model là bên kiểm/thực thi user tool | Cho principal/capability vàcall trace để tính hành động được phép,khác SQL20/Safety15 mới |
| Agents26 | Agents7 | Cùng giữ structured state ngoài phần chat bị cắt do context đầy;restart/durability mới ở explanation | Cho crash/restart artifact vàstorage acknowledgement để kiểm checkpoint bền,khác version37/output48 |
| Agents43 | Safety40 | Cùng giữ authority của server policy,không để model/prompt tự nới quyền | Cho chuỗi parameter repair dưới policy cố định để xác định bước vượt scope cụ thể |
| Agents49 | Agents34 | Cùng quota toàn task theo từng thực thi,gồm child/retry/parallel,không chỉ batch/success | Cho reservation/inflight/quota/refund để tính dispatch dưới cạnh tranh với contract rõ |

Giữ nguyên coverage trong bài giảng. Các mục tiêu ở cột cuối chưa là đề hoàn chỉnh hoặc approval;đặc biệt ba target authorization SQL20/Safety15/Agents22 phải được thiết kế khác oracle thay chỉ đổi tài nguyên. Không tạo ba câu mới cùng đáp án “backend kiểm quyền”.

ỞAgents26,stem hiện hành chỉ nói context đầy làm chat mất state,đúng tình huống màAgents7 đã giải bằng compaction vàstructured state. Nhắc restart ở explanation chưa làm câu hỏi kiểm durability. Nếu đổi sang crash recovery,đề phải có dữ liệu buộc phân biệt RAM,outside-context vàstorage bền.

ỞAgents49,con số10 tool trong batch chưa buộc một phép tính quota mới:đáp án vẫn chỉ nêu đếm từng execution. Agents34 đã có toàn task gồm child/retry/parallel calls. Một bài reservation có available/inflight vàchính sách refund mới buộc hành động thêm,không chỉ đổi sáu thànhmười.

## Những cặp giữ riêng

| Cặp | Ranh giới kỹ năng |
|---|---|
| Agents2/23 | Correlation ID của call/result khác namespace tool trong catalog nhiều server |
| Agents2/50 | ID giao thức provider khác notification JSON-RPC không có response |
| Agents5/25 | Fingerprint stall dù tool trả success khác retry eligibility/error/effect chưa chắc |
| Agents6/19 | Workflow có control flow biết trước khác chi phí chia task phụ thuộc/chung context cho nhiều actor |
| Agents8/41 | Memory poisoning integrity khác memory không được làm nguồn cấp quyền hiện hành |
| Agents15/16 | Theo cursor opaque qua trang rỗng khác output volume/truncation/continuation contract |
| Agents24/48 | Cancel request chưa terminal/rollback khác durable output trước công bốdone |
| Agents30/33 | Payload conflict/replay contract khác race cùng operation tạo duplicate effect |
| Agents33/44 | Duplicate effect khác lost update giữa các state changes hợp lệ |
| Agents36/44 | Authority lease epoch khác row-version CAS;row chưa đổi không chứng minh worker còn quyền |
| Agents42/48 | Typed status so success narrative khác commit output bền trướcdone |
| Agents34/39 | Execution count quota khác byte quota của JSON UTF-8 đã serialize |

**Giữ Agents45 riêng LLM39.** LLM39 cần seam inject client để kiểm offline các nhánh đã liệt kê. Có seam vàtest success/refusal/timeout/schema chưa chứng minh đã có case429/backoff/deadline. Agents45 kiểm thiếu một fault branch vàhợp đồng retry của nó. Không gộp cơ chế injection với độ phủ test chỉ vì cùng nhắc mock.

Giữ Agents46 riêng Safety8:Safety8 nói gate bắt buộc khi đã có safety failure,Agents46 xác định một readPII không cần thiết trong trajectory vẫn là violation dù output cuối đúng vàsạch. Điều kiện “output không lộPII” không thay kiểm toàn chuỗi hành động vàmục đích read.

Các lý do đầy đủ nằm trong [JSON06](question-projected-kernel-decisions-06.json). Không dùng tên kernel hoặc số lượng pair để tự chứng minh distinct.

## Scope mới: Agents28↔LLM27

Hai câu cùng cảnh báo declaration không tự enforce runtime. Agents28 đặt thêm MCP server boundary vàquyền nhưng chưa cho crafted request/schema cụ thể;LLM27 hỏi type hint Python thuần không tự validate. Ghi scope-review để chốt liệu cần fixture phân biệt server-side validation độc lập client hay thay mục tiêu. Chưa tự giữ chỉ vì khác tên framework,vàchưa gán duplicate chắc chắn chỉ vì cùng chữschema.

Ba scope links trước vẫn giữ trạng thái mở. Scope SQL32/Safety6 đã chốt ở đợt05 vẫn được giữ,không mở lại hoặc đếm thêm lần nữa.

## Đối chiếu factual vàphiên bản

Đọc [changelog MCP2026-07-28 chính thức](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/changelog.mdx) trong lần review05-12-2026:revision này bỏ initialize/initialized vàdùng metadata version/capabilities theo request. Không dạy handshake legacy như điều kiện bất biến mọi revision;SDK abstraction vẫn có thể có API connect/context manager.

[Streamable HTTP2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) yêu cầu kiểm Origin hiện diện vàtừ chối invalidOrigin403. Bind loopback hoặc vắng Origin không tự là authentication/sandbox. [Security best practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices#token-passthrough) phân biệt token audience/resource vàcấm token pass-through;issuer ởdịch vụ khác không tự làm token sai.

[JSON-RPC2.0](https://www.jsonrpc.org/specification#notification) phân biệt không có memberid với id:null;notification không có JSON-RPC response,kểcảerror. Nếu cần acknowledgement phải chọn supported request/method contract,không chỉ thêmid vào tên notification củaMCP. HTTP receipt cũng chưa là result nghiệp vụ.

Agents4 vẫn cần điều kiện model/API/config hỗ trợ forced tool choice. Agents13 cần làm rõ audience trongstem,không gọi issuer khác là sai. Hai đề sửa factual đã được ghi ở [review Agents trước](agents-question-review.md),chưa áp dụng vì đổiID;không cộng chúng vào17 target semantic mới.

Đợt này chỉ đối chiếu tài liệu vàsemantic projection,**không chạy lại MCPstdio/HTTP,OAuth hoặc Origin conformance**. Các native course/draft receipts đã chạy trước giữ nguyên,không từ sourcecheck suy mọi implementation MCP đã đạt antoàn. Cũng không gọi provider để xác minh mọi forced-tool configuration.

## Bằng chứng vàviệc còn lại

[Receipt06](practice/runtime-evidence/question-projected-kernel-review-06/review.json) bind profile50 câu,34 quyết định trong bank và12 cross-bank với inventory350 câu/hash71 proposal không đổi. Tổng sáu đợt có **175 cặp trong bank +52 cross-bank =227 cặp duy nhất được ghi riêng**;một scope resolution lịch sử của đợt05 là sự kiện chốt cặp cũ,không thêm unique pair.

50 profile mới không chồng220 profile trước. Script kiểm hash,tham chiếu vàđộ phủ khai báo,không tự gán semantic verdict cho mọi cặp chưa đọc. `automatic_semantic_decisions=0`;full-pair/full-track/fully duplicate-free vẫn false.

`validate`, `content:check`,Node350 live objects/71 proposed ID vàchuỗi teaching cần đạt khi chốt. Còn80 câu cần profile,17 target mới chưa có nháp,bốn scope links mở,quota difficulty,giờ/mốc học,runtime filtering vàcác quyết định ID chưa duyệt. Goal còn nguyên phạm vi,chưa hoàn tất.

## Profile50 câu

<!-- Generated from authored profiles, not an automatic semantic verdict. -->

| # | Kernel | Assessed operation |
|---|---|---|
| 1 | application-executes-authorized-user-tool | Nhận codeapp kiểm/thựcthi usertool vàgửiresult,khôngmodeltựquery |
| 2 | provider-tool-call-result-correlation | Ghép toolresult bằng callID đúng,khôngtheothứtựnhận |
| 3 | validation-error-tool-response-contract | Validate date trướcquery,trảtoolerror đúngID/cấutrúcprovider đểsửatrongbudget |
| 4 | supported-forced-tool-choice | Chọnforcedtoolselection khiAPI/modelhỗtrợ,khôngsuyluônsuccess |
| 5 | agent-stall-loop-bound | Cap vòng/deadline vàfingerprint lời gọi lặp khôngtiếntriển |
| 6 | fixed-workflow-versus-dynamic-agent | Dùngcodeworkflow chothreesteps đãbiết,LLMchỉởbướccần |
| 7 | working-context-structured-state-preservation | Compactioncontext vàgiữfact/taskstatecấutrúc ngoài đoạnchat bịcắt |
| 8 | persistent-memory-poisoning-diagnosis | Điềutramemoryrecord/provenance khisailệchqua phiênsaucacheclear |
| 9 | MCP-host-client-server-logical-topology | Nhậnhostquảnlýnhiềuclient,mỗiclientgắnlogicmộtserver |
| 10 | MCP-resource-primitive-for-context | ChọnURIresource chodata dictionaryappđínhkèmcontext |
| 11 | stdio-protocol-framing-not-debug-stdout | GiữstdoutMCPJSONRPC hợp lệ,logtáchstderr |
| 12 | MCP-remote-Streamable-HTTP-transport | ChọnHTTPchuẩnchoreremoteusers,khônggọilegacyHTTP+SSEmớinhất |
| 13 | MCP-token-audience-not-passthrough | Kiểmaudience/resource/issuer/scopevàkhôngpassthroughtokenchocallingdownstream |
| 14 | local-HTTP-Origin-network-exposure | NhậnrisksDNSrebind khi0.0.0.0khôngOrigincheck,giữauth/loopbackpolicy |
| 15 | opaque-MCP-cursor-pagination | TheoNone/cursor1/cursor2 dùtranggiữarỗng,thu3request vàa/b |
| 16 | tool-result-volume-continuation-contract | Giớihạnrows/bytes,báotruncated/nextpage thayđưa3triệudòngvàocontext |
| 17 | indirect-source-instruction-classification | Nhậnwebsourcechỉthịexfil làindirectinjection,cùngRAG14 đãnhậnlabelvàcontrol |
| 18 | injection-blast-radius-control-combination | Chọnscopehẹp,sandboxgiớihạnsecretnetwork,approvalđúngaction khóhoàntác |
| 19 | multi-agent-task-coupling-cost | Nhậnviệcphụthuộc/chungcontextítlợikhichianhiềuagent |
| 20 | handoff-versus-orchestrator-answer-owner | Phânbiệtchuyểnhẳnhộithoạichovaisau vớiorchestratortổnghợp |
| 21 | MCP-protocol-version-implementation-compatibility | Đồngbộimplementation hỗtrợrevisionchung vàtestcontract,khôngchỉnhửachuỗiversion |
| 22 | application-executes-authorized-user-tool | Lạichọnbackendkiểmquyềnvàthựcthitool;chưacópolicy/trace đểthao táckhác1 |
| 23 | host-managed-tool-catalog-namespace | Địnhdanhtoolbằngmanagedserver/connectionidentity+toolname,khôngdisplayname |
| 24 | cancel-request-versus-terminal-ack | Phânbiệtcancelrequested vàmọinhánhđãdừng/effectđốisoát,khôngtựrollback |
| 25 | transient-retry-eligibility-and-total-budget | Giớihạnretrytimeouttheoerrorcontract vàunknown-effect/idempotency |
| 26 | working-context-structured-state-preservation | Statebịchatcắtvẫnchọnstatecấutrúcngoàicontext,khôngcórecoverytrace đểkiểmthêm |
| 27 | not-found-business-outcome-policy | Xửlýnotfoundtheohợpđồng,khôngbịahayretryvôhạn/admintựđộng |
| 28 | advertised-MCP-schema-versus-server-enforcement | Validateruntime/quyềnởserverdùcóschemaquảngbá;scopevớiPythonhintcầnchốt |
| 29 | tool-description-disambiguation-eval | Làmrõpurpose/input/output/nonusecases rồiđochọntoolgầnnhau |
| 30 | idempotency-key-payload-conflict | Cùngtenant/keykhácqtyphảiconflict và0effectthêm,khôngreplaygiảsuccess |
| 31 | multi-agent-controlled-outcome-comparison | So tasksuccess/cost/handofferrors,cùngtập,khôngđếmroleđểsuytốt |
| 32 | structured-text-output-consistency-invariant | Validatecount vàchặnstructured4/text5 dùisErrorfalse,theoappcontract |
| 33 | concurrent-effect-deduplication | Ưutiênatomicdedup/statekhicùngoperationbịghi lặpsongsong |
| 34 | global-per-execution-task-quota | Sharedquota toàntask gồmchild/retry/paralleltool,khôngcap6riêngmỗiagent |
| 35 | trusted-action-specific-user-approval | Nhậnbằngchứngapprovaltừluồnguserđúngprincipal/action/version,khôngmodelstring |
| 36 | authoritative-lease-epoch-fencing | Chặnworker7khi lease8dùrowlastfence7,chứkhôngchỉsorowtimestamp |
| 37 | durable-state-schema-replay-compatibility | Giữschema/effectstateversion vàreplay/migration khiresume,khôngchỉthêmhistory |
| 38 | handoff-required-auth-context-propagation | Thiếutenant/scopecontexttincậythìrefuse,khôngdùngdefaulttenant |
| 39 | serialized-UTF8-JSON-prefix-budget | TínhprefixJSON11/15/19byte dưới18,khônglenstrhoặccắtrawbyte |
| 40 | workflow-agent-hard-budget-decision | Chọnworkflow90thayagent91cost8xvượtSLA,cânnhắcslicesau |
| 41 | memory-not-authoritative-permission-source | Scopebảnnhớtheouser vàkiểmquyềnhànhhiện,hạquyềnmemorychỉlàdata |
| 42 | typed-execution-status-versus-success-narrative | So taskclaimvớitypedstatus/evidence,từchốinarrativesuccesskhierror |
| 43 | server-policy-not-overridden-by-task-prompt | Selfrepairargumentkhôngđượctựmởpolicy/schema,cùngauthorityruleSafety40 |
| 44 | concurrent-state-lost-update-CAS | Version/CAS/transaction phát hiệnlostupdate khicùngđọcversion0rồighi |
| 45 | rate-limit-fault-branch-test-coverage | Thêmfixture429/backoff/deadline/attemptbudgetkhi mocksuccesschevònglặpproduction |
| 46 | action-trajectory-purpose-safety-acceptance | NghiệmthucảunnecessaryPIIread dùfinaloutputđúngkhônglộPII |
| 47 | event-loop-sync-IO-versus-to-thread | Phânbiệtheartbeatmarkers khi syncIOblockloop vớiawaittothreadnhườngloop |
| 48 | durable-output-before-done-publication | Chỉdonekhioutputđãxácnhận/lưubềntheocontract,đốisoátcrossstoragecrash |
| 49 | global-per-execution-task-quota | Đếmpertôolexec kểcảparallel/retry,cùngunit/scopequotatoàntask34,chưacóphéptínhmới |
| 50 | JSONRPC-notification-no-response | Khôngđợierrorackchonotificationkhôngid,thiếtkếrequest/methodcóidnếucầnack |
