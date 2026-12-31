# Catalog câu hỏi AI: 74 nháp đầy đủ, 35 target chưa viết, chưa áp dụng

Cập nhật: ba nháp Foundations36/43/49 đã có phần chuẩn bị ở HTTP vàbaseline, gồm SQL tối thiểu trước ledger.
Xem [review17](kernel-foundations-prerequisite-review-01.md),[clarification18](ledger-reading-clarification-01.md),
[Map11](question-draft-assessment-map-11.md) và [catalog kernel02](question-kernel-draft-progress-02.json).
Tổng74 nháp có map đề nghị,35 target chưa viết;chưa áp dụng hoặc nhận toàntrack hết trùng.
Nhận xét “bài chuẩn bị còn thiếu” ở dưới thuộc trạng thái lịch sử trước đợt17/18.

Ba nháp mới là [Foundations36/43/49](question-kernel-replacement-drafts-01.md),thuộc ba trong38 target bổ sung.
Chúng có oracle/native checks,Worker grading vàUI fixtures,nhưng bài chuẩn bị còn thiếu nên chưa đưa vào mốc thật.
71 nháp cũ giữ nguyên. Các báo cáo Graph/scope dưới đây ghi trạng thái lịch sử trước ba nháp mới;
không đếm38 target cộng74 nháp thành112 vị trí. Tổng tiềm năng vẫn109:74 đã viết và35 chưa viết.

Mới nhất: [Graph08](question-projected-kernel-review-08.md) hoàn tất profile350/350 câu,
thêm9 target Graph7/8/16/18/20/23/25/26/29. [Scope01](question-projected-scope-review-01.md)
chốt thêmSQL31/Agents28,giữLLM25/LLM27. Tổng38 target mới ngoài71 nháp hiện có;chưa có proposedID mới cho38 target.
Không còn scope link mở trong ledger,nhưng chưa rà hết mọi cặp vàchưa nghiệm thu không trùng toàntrack.
Danh sách38 target/oldID/canonical có trong [receipt scope](practice/runtime-evidence/question-projected-scope-review-01/review.json).
Tổng327 cặp được ghi riêng,không tăng vìhai lần chốt scope. Không đếm109 vị trí tiềm năng thành109 đề đã viết.
Các mục bên dưới giữ lịch sử các lô,các ID live và71 nháp đầy đủ chưa thay đổi.

Hiện hành: [kernel Agents06](question-projected-kernel-review-06.md) thêm5 target Agents17/22/26/43/49,
giữcanonical đề nghịRAG14/Agents1/Agents7/Safety40/Agents34. Tổng17 target mới ngoài71 đề đã viết,chưa có nháp/ID mới.
270 câu có profile,còn80 câu;227 cặp duy nhất ghi quyết định. Agents28/LLM27 cầnchốt scope,còn4 scope links mở.
Không áp dụng đề mới hoặc suyQAhash thànhfull semantic acceptance.

Hiện hành: [kernel Safety05](question-projected-kernel-review-05.md) thêm target Safety15,đề nghị giữRAG6.
Tổng12 target mới ngoài71 đề đã viết,chưa có nháp/ID mới. SQL32/Safety6 đã chốt distinct,không cần thaychỉ vìcùngredaction.
220 câu có profile,còn130 câu;181 cặp duy nhất vàmột scope-resolution được ghi riêng,không làfull semantic audit.
Scope links đang mở còn3;không ghi ngược các receipt trước đểxóa lịch sử.

Hiện hành: [kernel SQL04](question-projected-kernel-review-04.md) thêm3 target SQL16/20/35,
giữcanonical đề nghịSQL6/RAG6/SQL12. Tổng11 target mới ngoài71 đề đã viết,chưa có nháp/ID mới.
180 câu có profile,còn170 câu;111 cặp trong bank và30 cross-bank có quyết định riêng,không làfull pair audit.
SQL31↔LLM25 vàSQL32↔Safety6 cần chốt scope khi đọc cácbank sau;không coi scope link làduplicate chắc chắn.

Hiện hành: [kernel RAG03](question-projected-kernel-review-03.md) thêm4 target RAG20/26/28/37,
tổng8 target mới ngoài71 đề đã viết. Canonical mới đề nghị giữ RAG14/33/8/27,chưa áp dụng hoặc ghi ngược ledger cũ.
Đã profile140 câu,còn210 câu;84 cặp trong bank và20 cross-bank được ghi riêng,không đủ để nhận duplicate-free toàn track.
RAG31/LLM34/foundations18 làscope manifest cần đối chiếu LLMOps;chưa cộng thành duplicate chắc chắn.

Hiện hành: [kernel LLM02](question-projected-kernel-review-02.md) thêm target LLM14,canonical đề nghị giữLLM3.
Cộng target foundations36/43/49 thành4 target mới ngoài71 đề đã viết,chưa có nháp/ID mới cho4 target.
LLM34 có một scope-review chưa chốt,không cộng thành duplicate chắc chắn. Tổng90 câu có profile,còn260.
71 proposal cũ vàID live giữ nguyên;không ghi đè catalog15 để làm mất lịch sử ledger42.

Hiện hành: [review kernel foundations](question-projected-kernel-review-01.md) phát hiện thêm3 target36/43/49
ngoài71 đề đã viết;chưa có nháp/ID mới cho3 target. Canonical đề nghị giữ13 và31.
Đã profile50 câu,26 cặp trong bank và1 cặp chéo bank có lý do;không tự nhận full pair audit.
71 proposal hiện có vẫn chưa duyệt/áp dụng;catalog15 ledger42 giữ nguyên snapshot,không ghi đè để che target mới.

Hiện hành: [safety07 đã có bài chuẩn bị](cross-bank-safety-prerequisite-review-07.md),5 block mới/42 ca biên/5 transfer đạt.
[Catalog15](question-cross-bank-draft-progress-15.json) có42/42 target thêm đủ nháp vàchủ đề chuẩn bị,
tổng71 đề xuất chưa duyệt/áp dụng.[Map09](question-draft-assessment-map-09.md) đủ71/71,3 graph tùy chọn.
350 câu live giữ ID;12 presentation Library và5 viewport module đã kiểm,có ghi hạn chế ảnh dài.
Đủ prerequisite của ledger42 không đồng nghĩa semantic toàn350 câu/quota/giờ/path/runtime gating đã hoàn tất.
Các đoạn “5 chủ đề còn thiếu” dưới đây là lịch sử trước transition07,không sửa receipt gốc.

Hiện hành: [safety07](question-cross-bank-drafts-07.md) thêm năm đề cuối của ledger42,
tổng71 đề chưa duyệt/áp dụng.[Catalog14](question-cross-bank-draft-progress-14.json) có42/42 target thêm có nháp,
37 chủ đề đã dạy và5 chủ đề còn thiếu chuẩn bị;Map08 chỉ66 nháp trước.
Native35 ca biên/HTTP-ZIP-SQLite thật,grade50 probe,Exam30 presentation đạt;350 câu live giữ ID.
Đây chưa là semantic review mọi cặp,không nghiệm thu toàn track hoặc tự áp dụng các stem khác ID.

Hiện hành: [safety06 đã có bài chuẩn bị](cross-bank-safety-prerequisite-review-06.md),6 block mới/55 ca biên
và6 fixture chuyển kiến thức đạt,12 presentation Library đạt;ảnh dài có hạn chế được ghi rõ.
[Catalog13](question-cross-bank-draft-progress-13.json):37/42 target thêm có đề và37 chủ đề đã dạy,còn5 target safety.
[Map08](question-draft-assessment-map-08.md):66/66 đề xuất,3 graph tùy chọn;chưa áp dụng hoặc lọc chapter trong app.
350 câu live giữ nguyên;difficulty safety giả định8/25/7 còn thiếu1 câu khó so quota.
Các đoạn thiếu prerequisite của nháp06 bên dưới là lịch sử,receipt gốc giữ nguyên.

Hiện hành: [safety06](question-cross-bank-drafts-06.md) thêm sáu đề, tổng66 đề chưa duyệt/áp dụng.
[Catalog12](question-cross-bank-draft-progress-12.json):37/42 target bổ sung có nháp,31 chủ đề đã dạy,
sáu chủ đề mới thiếu bài chuẩn bị,còn5 target chưa có đề. Map07 chỉ60 nháp trước,không tự nhận66.
Native46 ca biên,Worker grade60 probe,Exam36 presentation đạt;350 câu live/ID giữ nguyên.
Phân bổ safety giả định8/25/7,còn thiếu1 câu khó;chưa seed/deploy,full duplicate-free chưa đạt.

Hiện hành: [bốn chủ đề ops05 còn lại đã dạy/kiểm](cross-bank-ops-remaining-prerequisite-review-05.md),
4 block mới/33 ca biên/4 transfer và24 presentation đạt.[Map07](question-draft-assessment-map-07.md) có60/60 proposal,
3 graph tùy chọn;[catalog11](question-cross-bank-draft-progress-11.json) ghi31/42 target thêm đã có đề+phần chuẩn bị.
Cả8 ops05 đã có chủ đề chuẩn bị qua hai transition;còn11 target safety chưa có đề đầy đủ.60 proposal chưa duyệt/áp dụng,
350 câu hiện hành giữ ID.App chưa lọc chapter hoặc map toàn350 câu;quota khó/semantic toàn bank chưa nghiệm thu.
Các đoạn còn4 ops thiếu prerequisite/map56 bên dưới là lịch sử trước phần chuẩn bị mới;không sửa hash/cờ receipt gốc.

Hiện hành: [bốn chủ đề core ops05 đã được dạy/kiểm](cross-bank-ops-core-prerequisite-review-05.md),
4 block/40 ca biên/4 transfer và12 presentation Library đạt.[Map06](question-draft-assessment-map-06.md) có56/60 proposal;
[catalog10](question-cross-bank-draft-progress-10.json) ghi31/42 target thêm đã có đề,27 đã có phần chuẩn bị.
Còn4 ops15/33/46/9 thiếu chuẩn bị và11 safety target chưa có đề;không coi11 là toàn bộ việc còn lại.
350 câu/ID giữ nguyên,chưa áp dụng hoặc seed/deploy bản sửa mới.App chưa lọc chapter,quota khó/semantic chưa nghiệm thu.
Những đoạn ghi8 đề thiếu prerequisite/map52 bên dưới là lịch sử trước phần core.

Hiện hành: [8 nháp LLMOps lô05](question-cross-bank-drafts-05.md) có8 oracle/50 ca biên,80 probe Worker,
48 presentation đạt. [Catalog09](question-cross-bank-draft-progress-09.json):31/42 target thêm đã có đề,còn11 safety duplicate;
cả3 scope revision đã có nháp,tổng60 proposal chưa duyệt/áp dụng.23 target thêm đã có phần chuẩn bị,
8 ops mới chưa đủ;map05 vẫn52 hàng.App chưa lọc chapter,350 câu hiện hành giữ nguyên ID.
Node60 ID không collision/normalized stem trùng mới không chứng minh đã hết trùng ý toàn bank.
Lô mới chưa seed/deploy.Các đoạn số52/19 bên dưới là lịch sử trước lô05.

Hiện hành: [phần chuẩn bị cho năm đề agent/MCP04 đã dạy/kiểm](cross-bank-agent-prerequisite-review-04.md),
gồm body-byte budget,I/O scheduler,MCP pagination thật,ledger payload conflict vàfencing epoch.
[Map05](question-draft-assessment-map-05.md) có52 proposal/3 graph tùy chọn;[catalog08](question-cross-bank-draft-progress-08.json)
ghi23/42 target thêm đã có đề và chủ đề chuẩn bị,còn19.6 block mới/40 ca biên/5 transfer và18 presentation Library đạt.
350 câu/ID hiện hành giữ nguyên;chưa áp dụng hoặc seed/deploy bản sửa mới. App chưa lọc chapter,quota khó vàsemantic
toàn bank vẫn chưa nghiệm thu. Các cờ thiếu prerequisite/map47 dưới đây là lịch sử trước lô bài B5 mới.

Hiện hành: [năm đề agent/MCP lô04](question-cross-bank-drafts-04.md) chạyMCP stdio thật,thread/event loop,
SQLite vàencoderJSON:5 oracle/37 ca biên,50 probe Worker và30 presentation đạt. [Catalog07](question-cross-bank-draft-progress-07.json)
ghi23/42 target thêm đã soạn,còn19; tổng52 proposal chưa duyệt/áp dụng.18 target thêm đã có phần chuẩn bị,
năm agent mới chưa đủ. Map04 vẫn47 hàng;350 câu/ID hiện hành không đổi. Projection agent thiếu3 khó,RAG1,SQL2
theo quota cũ;không tự nâng nhãn hoặc nhận hết trùng ý. Các đoạn số47/24 ở dưới là lịch sử trước lô04.

Hiện hành: [phần chuẩn bị của năm nháp RAG/LLM03 đã được dạy/kiểm](cross-bank-rag-prerequisite-review-03.md),
gồm finite guard trong chính bài retrieval,alignment exact-match,nDCG,packing và percentile gộp.
[Map04](question-draft-assessment-map-04.md) gồm47 proposal/3 graph tùy chọn;[catalog06](question-cross-bank-draft-progress-06.json)
ghi18/42 target thêm đã có đề+phần chuẩn bị,còn24 chưa có đề đầy đủ.49 ca biên/5 transfer fixture và18 presentation Library đạt;
không áp dụng đề hoặc đổi350 ID hiện hành. App chưa lọc chapter,projection khó RAG/SQL còn thiếu,semantic toàn bank chưa xong.
Các ghi chú thiếu prerequisite/map42 dưới đây mô tả thời điểm trước lô bài mới;không sửa cờ/hash receipt cũ.

Hiện hành: [năm nháp RAG/LLM lô03](question-cross-bank-drafts-03.md) đã có đề/oracle,52 ca biên,
50 probe body Worker và30 presentation fixture đạt. [Catalog05](question-cross-bank-draft-progress-05.json)
ghi18/42 target thêm đã soạn,còn24 (22 duplicate+2 scope). Tổng47 proposal chưa được duyệt/áp dụng;
350 câu hiện hành giữ nguyên.13 target thêm đã có bài chuẩn bị,năm mới chưa đủ; map03 vẫn42 hàng.
Projection còn thiếu1 khó RAG/2 khó SQL theo quota cũ. Không dùng exact ID/stem check để nhận hết trùng ý.
Release `644a097` đã deploy các bài hoàn thiện trước lô này, không bao gồm năm đề mới. Phần dưới là lịch sử.

Mới nhất: [phần chuẩn bị7 nháp SQL lô02 đã bổ sung/kiểm](cross-bank-sql-prerequisite-review-02.md),
[map03 hiện42 proposal](question-draft-assessment-map-03.md), [catalog04](question-cross-bank-draft-progress-04.json)
ghi13/42 target thêm đã có đề+bài chuẩn bị,còn29 chưa có đề đầy đủ.35 nháp trước và7 nháp SQL đều chưa áp dụng;
350 ID hiện hành giữ nguyên. Runtime chapter filter và thiếu2 câu khó SQL vẫn chưa giải quyết.
Receipt/draft cũ giữ trạng thái thời điểm lập; xem bản hiện hành này cho tiến độ mới, không sửa hash lịch sử.

Mới nhất: đã có thêm [7 nháp SQL lô02](question-cross-bank-drafts-02.md),7 oracle/30 ca biên SQLite thật đạt.
[Catalog03](question-cross-bank-draft-progress-03.json) ghi13/42 target thêm đã có đề,còn29; tổng42 proposal gồm29 cũ+13 thêm,
chưa áp dụng. Bảy đề SQL còn cần phần chuẩn bị và kiểm render/grading; map02 vẫn35 hàng. Các con số35/36 bên dưới
là lịch sử trước lô02. Không dùng ID checker hoặc oracle đạt để nhận toàn bank đã hết trùng ý.

Trạng thái mới nhất: [sáu chủ đề chuẩn bị của lô thêm đã được dạy/kiểm](cross-bank-prerequisite-review-01.md),
[map02 có35 nháp](question-draft-assessment-map-02.md) và [catalog tiến độ02](question-cross-bank-draft-progress-02.json)
ghi36 target thêm chưa có đề đầy đủ.60 phép chấm body Worker và36 presentation fixture đạt cho sáu đề mới,
không phải kiểm API/D1 hoặc duyệt áp dụng.35 proposal vẫn chưa áp dụng, chapter filter chưa triển khai.
Các đoạn sau là lịch sử các phiên bản trước; cờ thiếu prerequisite trong draft/report ban đầu giữ nguyên để đối chiếu.

Catalog này giữ29 nháp gốc. Ngoài ra đã có [lô6 đề xuyên bank](question-cross-bank-drafts-01.md),
được theo dõi riêng trong [tiến độ42 target](question-cross-bank-draft-progress.json):6 đã soạn,
36 chưa có đề đầy đủ. Tổng hiện35 proposal chưa áp dụng; sáu đề mới chưa đủ prerequisite.
Các con số42/29 ở các đoạn lịch sử bên dưới mô tả trước lô bổ sung, không phải tiến độ mới nhất.

Đã có [đề xuất xếp29 nháp sau prerequisite](question-draft-assessment-map.md),
không phải duyệt đề hoặc mapping toàn350 câu. App hiện lọc domain, chưa cưỡng chế chapter;
registry checkpoint được ghi riêng thành đề xuất code, chưa sửa API/schema/YAML.

Cập nhật graph tùy chọn: [ba chủ đề prerequisite còn lại đã có bài và kiểm thực tế](optional-graph-prerequisite-review.md),
gồm path/endpoint DISTINCT, dynamic property/allowlist và scope blank node RDF. Neo4j/RDFLib thật,
13 query/2 block Python/12 ca biên và12 presentation đạt. Graph không phải điều kiện bậc bắt buộc.
Như vậy các chủ đề chuẩn bị của29 nháp cũ đã có bài; chưa có nghĩa29 đề được duyệt/áp dụng hoặc
assessment-map/semantic đã nghiệm thu.42 target xuyên bank vẫn cần đề thay. Kiểm source hiện hành
bằng `practice/check_teaching_review_chain.py`; các receipt/draft cũ giữ nguyên theo thời điểm lập.

Cập nhật B6: [bốn chủ đề prerequisite ops đã có bài/ví dụ](b6-prerequisite-review.md), gồm
critical path/join, export sampling theo outcome, hòa vốn cache và paired outcomes/tie.
OTel SDK/export thật nhưng timestamp critical path giả định; không có live judge/provider benchmark.
Ba chủ đề graph còn chuẩn bị; mọi stem/ID/nháp vẫn chưa áp dụng, adoption/semantic chưa nghiệm thu.

Cập nhật B5: [bốn chủ đề prerequisite agents/MCP đã có bài và kiểm thực tế](b5-prerequisite-review.md).
Hai kết nối stdio và ba message HTTP dùng SDK2.3.0/protocol2026-07-28; cancellation chỉ kiểm local.
Nháp/ID vẫn nguyên; ops/graph còn rà và adoption assessment-map/semantic chưa nghiệm thu.

Cập nhật B4 an toàn: [năm chủ đề prerequisite safety đã có bài/ví dụ](b4-safety-prerequisite-review.md).
Đã kiểm Excel thật cho CSV/ô workbook text và Chrome thật cho DOM; không nhận các thử import
Text chưa đạt là mitigation. Nháp và ID không đổi; agents/MCP/ops/graph còn đối chiếu chuẩn bị.

Cập nhật sau B4 SQL: [NOT IN/NULL, ON/WHERE và SUM(DISTINCT) đã có bài/ví dụ chạy](b4-prerequisite-review.md).
Mười nháp lô02 nay có chủ đề prerequisite tương ứng; chưa thay stem/ID, chưa nghiệm thu đề xuyên bank
hoặc cập nhật assessment-map. Safety/agents/ops/graph còn đối chiếu phần chuẩn bị.

Cập nhật sau B3: [năm chủ đề prerequisite RAG đã bổ sung/kiểm ví dụ](b3-prerequisite-review.md),
gồm span Unicode, hai oracle recall, RRF, MRR cutoff/no-hit và role encoder. Không thay câu/ID.
Q45 span cần học ingestion trước, không tự đưa vào checkpoint RAG đầu. SQL còn thiếu phần chuẩn bị.
Lệnh kiểm source hiện hành vẫn là `practice/check_teaching_review_chain.py` và Node checker.

Cập nhật sau B2: [attention/schema đã bổ sung bài chuẩn bị](b2-prerequisite-review.md) cho hai nháp
llm-basics Q35/Q32. Kiểm source hiện hành bằng `practice/check_teaching_review_chain.py` và Node checker.
Nháp không đổi; prerequisite RAG/SQL còn thiếu, chưa áp dụng bất kỳ stem/ID mới nào.

Cập nhật prerequisite B1: [hai bài CSV/HTTP đã bổ sung và chạy ví dụ](b1-prerequisite-review.md),
giải quyết phần chuẩn bị của ba nháp foundations mà không thay câu/ID. Các nháp và receipt cũ giữ nguyên;
trạng thái prerequisite trong draft mô tả thời điểm lập nháp. Với source mới dùng
`practice/check_b1_prerequisite_transition.py` và Node checker phía dưới. Python catalog checker
có guard88 file bên dưới là kiểm phiên bản trước sửa hai bài, không còn là lệnh kiểm source hiện hành.

Đủ29 cặp nghi trùng đã được ghi từ các lô first-pass đều đã có một đề thay đầy đủ, kèm old→new, đáp án, lời giải, kiểm oracle và prerequisite. Tất cả vẫn ở file nháp ngoài ngân hàng câu hỏi, chưa được duyệt và không làm đổi350 ID câu hiện hành. Số29 không đại diện tổng số trùng cuối cùng: audit xuyên bank chưa hoàn tất.

Cập nhật review xuyên bank: [36 nhóm/67 cặp](question-cross-bank-review-01.md) dẫn tới39 câu lặp bổ sung và3 mục cần làm rõ phép đánh giá, ngoài29 bản nháp này. Tổng tập ID cần xử lý hiện là71, chưa cộng bốn stem factual riêng. Chưa viết đề thay cho42 mục mới và chưa quyết định giảm/đổi blueprint; không thêm filler hoặc tự xóa câu chỉ để xử lý số lượng.

| Lô | Số đề | Phạm vi | Bảng ID, đề và bằng chứng |
|---|---:|---|---|
|01|3|foundations Q39/Q40/Q41|[CSV/HTTP/deadline](question-replacement-drafts-01.md)|
|02|10|llm-basics2,rag5,text-to-sql3|[LLM/RAG/SQL](question-replacement-drafts-02.md)|
|03|9|safety5,agents4|[Safety/Agent/MCP](question-replacement-drafts-03.md)|
|04|7|llmops4,graph3|[LLMOps/Graph](question-replacement-drafts-04.md)|
|Tổng|29|Một đề thay cho mỗi cặp cũ|Không thêm/xóa câu hiện hành trong lượt lập đề xuất|

Mỗi lô có JSON chứa nguyên stem/options/answer/explanation và định danh gốc; bảng Markdown ghi ID dự kiến. Loại câu và difficulty tại vị trí cũ được giữ trong bản nháp, chưa phải đo độ khó thực tế. Hai hướng đã bị loại trước duyệt: agentsQ23/readOnlyHint quá gần agentsQ15, và graphQ24/OPTIONALMATCH quá gần đề SQLQ36 mới. Bản nháp hiện hành lần lượt kiểm namespace nhiều server và dynamic property.

## Kiểm đối chiếu hiện hành

`python content/tracks/ai-eng/practice/check_question_replacement_catalog.py` kiểm nguồn hiện hành và receipts theo đúng phạm vi:

- Đủ29 cặp cũ, không đếm lặp; đủ29 old IDs khác nhau và29 new IDs dự kiến khác nhau.
- Đọc lại tám YAML bank và so cả350 object câu hỏi với snapshot trước lập đề xuất; không chỉ so stem hoặc tổng số.
- Hash88 file học vẫn nguyên; mọi type/difficulty giữ theo vị trí cũ, mọi file prerequisite được dẫn đều tồn tại.
- Mỗi mapping, đề đầy đủ và hash nháp khớp receipt đúng phiên bản; amendment namespace nối về bản và helper cũ được lưu nguyên.
- Không có ID mới dự kiến trùng350 ID hiện hành hoặc trùng giữa các đề nháp. Nếu về sau được duyệt thay một-đổi-một thì số câu dự kiến vẫn350, nhưng chưa có migration/retirement nào được áp dụng.

`node content/tracks/ai-eng/practice/check_question_draft_ids.mjs` kiểm độc lập bằng Node/YAML: so đủ350 câu trước/hiện hành và29 ID đề xuất tính lại với receipts Python. Kết quả0 ID hiện hành thay đổi,29 ID dự kiến khớp, không áp dụng.

Hai checker này chỉ đọc file, không cần bật lại Neo4j/Chrome/MCP và không ghi lại receipts lịch sử. Các native helper của từng lô kiểm đúng môi trường được mô tả; không nhận toàn bộ model/provider hoặc mọi loại lỗi đã được kiểm. CSV mới kiểm serialization, chưa có Excel/LibreOffice; đây vẫn là giới hạn mở.

## Điều kiện còn thiếu trước khi áp dụng

1. Hoàn tất review trùng ý xuyên350 câu và so các đề nháp với bank hiện hành. Đối chiếu các câu gần nhất/không trùng stem chưa đủ cho nghiệm thu toàn bank; có thể phát hiện thêm component hoặc phải đổi đề đã viết.
2. Bổ sung bài chuẩn bị trước nơi dùng kiến thức mới, theo file/mục đã ghi ở từng draft. Không đưa câu mới vào checkpoint trước bài dạy và không phát sinh kiến thức chỉ có ở thẻ nhưng chưa giải thích trong bài.
3. Có quyết định rõ cho29 thay stem/ID và bốn stem sửa factual riêng đã nêu trong first-pass. Các lần duyệt thay câu data-eng/en/fr/de trước đây không được coi là đã duyệt29 câu AI này. Cần đối chiếu component cuối để không thay/retire cùng một câu hai lần.
4. Sau duyệt, áp dụng theo lô và kiểm đầy đủ schema, câu/đáp án, worker/UI, phân bổ difficulty, checkpoint/domain, và old→new bằng script. Nếu cần retirement để tránh seed giữ bản cũ, phải dùng cơ chế có kiểm lịch sử bài làm; chưa thực thi trong lượt lập đề này.
5. Không seed/deploy toàn curriculum đang review. Đợt release77 thẻ `aa9da7e` có phạm vi riêng, không phê duyệt thay stem, gộp thẻ, migration23 ID hoặc nghiệm thu track.

Full-track-review-complete, fully-duplicate-free và cross-bank-semantic-audit-complete vẫn false. Không xin duyệt áp dụng cả lô khi phần audit/prerequisite còn chưa hoàn chỉnh; tiếp tục các phần review độc lập trước.
