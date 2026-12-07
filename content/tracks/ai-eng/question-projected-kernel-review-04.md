# Review kỹ năng Text-to-SQL trong projection71 đề xuất

Đã đọc đủ40 câu Text-to-SQL theo stem/options/answer/explanation. Ghi **27 quyết định cặp trong bank và10 cross-bank**, nâng tổng lên **180/350 câu có profile**;còn170 câu chưa có profile trong lượt rà này. Không coi profile180 câu là đã so mọi cặp của180 câu hoặc61.075 cặp toàn ngân hàng.

Phát hiện thêm **3 target SQL16/20/35** ngoài71 đề đã viết. Cộng tám target của foundations/LLM/RAG thành **11 target mới**, chưa có đề thay đầy đủ hoặc proposed ID mới. Ghi thêm hai liên kết scope cần xử lý với LLM/Safety;chưa tự đếm chúng là duplicate chắc chắn. Không sửa câu hiện hành, ID hoặc bài giảng, chưa seed/deploy.

## Ba target mới và canonical

| Target | Canonical đề nghị giữ | Thao tác đang lặp | Mục tiêu mới cần đối chiếu trước khi viết |
|---|---|---|---|
| SQL16 | SQL6 | LIMIT chỉ giới hạn output rows,không bảo đảm ít work/deadline;16 chưa cho query/plan để đọc thêm | Cho query/plan/cardinality để chọn optimization cụ thể theo ràng buộc |
| SQL20 | RAG6 | Cưỡng chế quyền đọc tại backend thay prompt/UI/modelclaim;đổi retrieval filter sang tenant WHERE chưa tạo oracle mới | Cho query/policy aggregate hoặc RLS fixture để kiểm vị trí filter trước tổng hợp |
| SQL35 | SQL12 | So giá trị/identity kết quả theo rubric,không chỉ số hàng;35 chưa có hai result bags để so | Cho bags cùng cardinality vàset nhưng khác multiplicity,buộc tính Counter theo row |

SQL16 có triệu chứng query chậm nhưng đáp án vẫn chỉ nhắc plan/join/timeout. Không có query hoặc plan để người học thật sự chẩn đoán tối ưu. Vì vậy giữ nguyên nguyên tắc trong SQL6,bài giảng vàthực hành;vị trí câu16 nên dành cho thao tác có input/oracle riêng.

SQL35 nói query sai khách nhưng cùng số hàng;đáp án chỉ lặp phải so đúng giá trị/identity đã nằm trong comparator của SQL12. Một counterexample có gold/predicted rows cụ thể vàmultiplicity khác mới buộc thêm phép kiểm được chấm,thay nhắc quy tắc chung.

SQL20 là **canonical chéo bank**: RAG6 đã kiểm backend filter quyền đọc,không giao model quyết. Câu SQL20 chưa có policy/query cụ thể để chứng minh khác biệt về aggregate leakage hoặc database enforcement. Không xóa coverage tenant isolation: giữ ở bài giảng vàđề mới có fixture nếu được chốt. Recorder v4 ghi rõ canonical bank/id vàyêu cầu có pair decision chéo bank tương ứng,không nhầm RAG6 với SQL6 hoặc sửa v3/receipt cũ.

Các mục tiêu trong bảng chưa là đề thay hoàn chỉnh hoặc approval;chưa cộng vào71 proposal có sẵn vàchưa điều chỉnh difficulty chỉ để đủ tỷ lệ.

## Các thao tác riêng cần giữ

| Cặp | Vì sao khác nhau |
|---|---|
| SQL2/24 | Nhận GROUP BY khác tính WHERE loạiA trước SUM,HAVING giữA6+6=12 |
| SQL7/14 | Binding value không tự escape wildcard LIKE;14 cần dựng literal-prefix pattern đúng |
| SQL9/29 | COUNT DISTINCT theo ticket identity khác SUM DISTINCT amount;hai order cùng100 vẫn phải tổng200 |
| SQL17/37 | Mẫu số0 cần policy undefined;integer division2/5 sai do cast timing dù mẫu số5 hợp lệ |
| SQL19/38 | Correlation của EXISTS khác NULL trong NOT IN;hai oracle result sets riêng |
| SQL21/37 | Pooled ratio so mean-of-rates là weighting;cast trước/sau chia là type/operator |
| SQL22/33 | Chọn outer join khác tính COUNT hàng/key/nullable attribute với NULL-extended row |
| SQL22/36 | Biết LEFT JOIN chưa xác định predicateON/WHERE giữT1/T2/T3 haychỉT1 |
| SQL23/34 | Count/page cùng filter khác theo lịch WAL để tìm thời điểm first-read snapshot |
| SQL30/40 | Chốt timezone là contract;40 phải tính thứ tự TEXT so thứ tự instant sau offset |
| SQL15/39 | Rào regex SELECT khác đường preflight admin/multi-statement trước execute readonly |

Giữ SQL4/11/25 với prerequisite chung nhưng mục tiêu khác:nguồn catalog đáng tin,phản ứng không tự tạo bảng cho query bịa,vàcập nhật schema context khi migration. Không tự nhận dùng catalog đúng là đã có workflow repair/change control đúng.

Giữ SQL8/18:biết reference query là oracle khác thiết kế fixture phân biệt khi hai query cùng trả rỗng. Nhiều fixture vẫn chưa là chứng minh tương đương SQL trên mọi database. Giữ SQL27/32:log đủ attempts khác giới hạn thông tin trả cho từng audience;sửa một phần chưa tự sửa phần còn lại.

Toàn bộ quyết định nằm trong [JSON04](question-projected-kernel-decisions-04.json). Các lý do là review thủ công,không suy từ hai tên kernel khác nhau rằng câu đã distinct.

## Hai scope cần chốt tiếp

**SQL31↔LLM25.** Cảhai cảnh báo structural pass chưa chứng minh task correctness. SQL31 có syntax100%/execution60% nhưng chưa đưa query,error trace hoặc nhóm lỗi cụ thể. Đã ghi scope-review để xác định liệu cần một bài chẩn đoán SQL thật hay thay mục tiêu,không tự gán duplicate từ mỗi chữvalidation.

**SQL32↔Safety6.** Safety6 yêu cầu redact trước mọi sink;SQL32 nói public error so internal log có quyền. Có thể giữ riêng nếu câu buộc map error payload/code theo audience,nhưng phiên bản hiện hành chưa cho mapping đó. Đã đọc trực tiếp Safety6 để spot check,**chưa lập profile toàn bank Safety** hoặc tăng count profile ngoài40 câu SQL.

Cùng hai liên kết manifest đã mở ở đợt trước,hiện có **4 scope links đang chờ**,không phải bốn duplicate đã xác nhận. Cụm manifest có hai liên kết trong cùng một họ câu;không nhân số target theo số liên kết.

## Factual vàbằng chứng

Đối chiếu [tài liệu PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/sql-explain.html) trong lần đọc05-12-2026:ANALYZE thực sự chạy statement vàside effect có thể xảy ra. Không đánh đồng plain EXPLAIN với EXPLAIN ANALYZE hoặc khái quát mọi engine/host function. Đợt này không chạy PostgreSQL hoặc SQL có quyền admin.

[SQLite isolation](https://www.sqlite.org/isolation.html) mô tả snapshot read transaction trong WAL. Câu34 còn cố định BEGIN deferred,first read,lịch commit vàkhông shared-cache/read_uncommitted;không bỏ các điều kiện đó để nhận mọi engine cố định snapshot cùng thời điểm. Đây là review projection vàđối chiếu tài liệu;receipt native SQL đã có giữ nguyên,chưa chạy lại toàn bộ course blocks ở đợt này.

[Receipt04](practice/runtime-evidence/question-projected-kernel-review-04/review.json) bind payload40 câu,27 cặp trong bank và10 cross-bank với inventory350 câu và71 proposal không đổi. Tổng bốn đợt có **111 quyết định cặp trong bank +30 cross-bank =141 cặp duy nhất được ghi riêng**. Riêng40 câu SQL có780 cặp có thể so;script không tự gán verdict cho các cặp chưa đọc.

Các hash kiểm input vàtham chiếu,không chứng minh semantic verdict bằng số học. `automatic_semantic_decisions=0`;full-pair/full-track/fully duplicate-free vẫn false. `validate`, `content:check`,Node350 live objects/71 proposed ID vàchuỗi teaching cần đạt khi chốt. Còn170 câu cần profile,11 target mới chưa có nháp,scope mở,quota difficulty,giờ/mốc học,runtime filtering vàcác quyết định ID chưa duyệt trong phạm vi goal.

## Profile40 câu

<!-- Generated from authored profiles, not an automatic semantic verdict. -->

| # | Kernel | Assessed operation |
|---|---|---|
| 1 | table-grain-definition | Nhận đơn vịmỗi hàng làgrain |
| 2 | GROUP-BY-partition-role | Chọn GROUP BY đểđếm theo customer |
| 3 | SQL-NULL-test-syntax | Chọn IS NULL thay =NULL hoặcchuỗi NULL |
| 4 | trusted-schema-catalog-role | Dùng catalog/schema DB đãkiểm đểđối chiếu tên bảng/cột |
| 5 | query-runner-minimum-read-authority | Chọn chỉđọc dữliệu đượcphép thay quyềnadmin |
| 6 | LIMIT-rows-not-work-budget | Tách sốhàng trảvề với côngviệc quét/join/sort |
| 7 | parameter-value-not-identifier-binding | Bind datavalue tách khỏi cúpháp,không tựbind tênbảng |
| 8 | reference-query-oracle-role | Nhận reference query đãkiểm lànguồn expectedresults |
| 9 | join-fanout-ticket-count | Đếm theo ticketidentity hoặcpreaggregateevent khi join nhân hàng |
| 10 | business-metric-contract-clarification | Làm rõ tử/mẫu/thờigian trước sinhSQL khiyêu cầu mơhồ |
| 11 | unknown-schema-object-rejection | Từchối/sửa query dùngbảng khôngtồn tại,không tựtạo bảng đểchiều model |
| 12 | result-value-identity-comparison | So kếtquả theo bag/set rubric vàgiátrị,không épSQLtext/order khôngyêu cầu |
| 13 | top-N-order-and-tie-contract | Giữ order/topset/tierule khi yêu cầu top3 |
| 14 | LIKE-literal-prefix-escape | Escape inputpercent/underscore rồi thêm appwildcard vàbindpattern |
| 15 | SELECT-regex-not-execution-policy | Nhận regex chữSELECT khôngthay syntax/object/function/right/resource policy |
| 16 | LIMIT-rows-not-work-budget | LIMIT nhỏ nhưngchậm vẫn chọnplan/join/timeout,không cóplan hoặcquery đểphân tích mới |
| 17 | zero-denominator-fixture-policy | Chuẩn bịfixturedenominator0 cùngoracle undefined/null thaybỏ lỗi |
| 18 | discriminating-SQL-equivalence-fixtures | Không suy querytươngđương từcùngkếtquả trênbảngrỗng;thêm dữliệu phânbiệt |
| 19 | correlated-versus-global-EXISTS | Tính Q1A/B vàQ2A khiEXISTS có/không correlation |
| 20 | backend-mandatory-tenant-read-boundary | Cưỡngchế tenant filter ởbackend/DB thayprompt/UI,không cópredicate cụthể đểkiểm thêm |
| 21 | pooled-ratio-versus-mean-of-rates | Phân biệt AVG phầntrăm nhóm với SUMdone/SUMtotal theo metric tổng |
| 22 | outer-join-no-event-preservation | Chọn LEFT JOIN/NULL handling đểgiữ ticketkhôngevent |
| 23 | page-count-same-filter-contract | Tách tổngCOUNT vàpageLIMIT nhưngcùng grain/filter/quyền,nhấtquánsnapshot nếucần |
| 24 | WHERE-versus-HAVING-stage | Tính rowfilter chỉB so groupfilter A/B từamount6+6/11/2 |
| 25 | schema-context-version-regression | Đồngbộ schemacontext khiDB đổi vàkiểmregression,không retryinput cũ |
| 26 | NULL-versus-empty-value-equivalence | Giữ distinction NULL/rỗng theo rubric thayreplace mặcđịnh |
| 27 | SQL-repair-attempt-audit | Ghi từngattempt/lỗi antoàn/finalstatus thaychỉquerycuối thànhcông |
| 28 | schema-allowlist-expansion-review | Mởbảng theo mụcđích/principal/testupdated,không theo modelgợi ý |
| 29 | SUM-DISTINCT-value-versus-identity | Tính200 cho2order cùngamount,không SUM DISTINCTamount100 hoặcjoinSUM300 |
| 30 | business-timezone-now-contract | Chốt timezone/now/window trướcquery ngàykhôngrõ |
| 31 | syntax-versus-execution-correctness-scope | Chuyển phân tíchsemanticresult khi syntax100/execution60;scope cầnsoLLM25 |
| 32 | SQL-error-audience-and-log-scope | Thôngbáouser antoàn vàlognội bộ cóquyền/redact;scope cầnsoSafety6 |
| 33 | outer-join-COUNT-row-key-nullable-attribute | Tính3COUNT choA(2,2,1),B(1,0,0) vàphân biệt NULLattribute vớinomatch |
| 34 | WAL-first-read-snapshot-timing | Theo lịchBEGIN/commit/read đểthấy count2/listA,B trongreadtransaction |
| 35 | result-value-identity-comparison | Sốhàng đúngchưađủ nênso giátrị/identity vớioracle,cùngcomparator12 chưa cófixture riêng |
| 36 | outer-join-ON-versus-WHERE-predicate | Tính ON giữT1/T2/T3 nhưngWHERE chỉT1 do NULLextension |
| 37 | integer-division-cast-timing | Tính0,0.0,0.4 khi casttrước/sau phépchia2/5 |
| 38 | NULL-NOT-IN-versus-correlated-NOT-EXISTS | Tính[] so[B] khitậpNOTIN cóNULL |
| 39 | preflight-privilege-and-statement-boundary | Giới hạnmộtstatement vàleastpriv ởcả bướcprepare/EXPLAIN lẫnexecute |
| 40 | timestamp-TEXT-versus-instant-order | Tính B/A theoBINARYtext soA/B theojulianday vớiUTCoffset |
