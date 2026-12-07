# Review kỹ năng LLMOps trong projection 71 đề xuất

Đã đọc đủ 50 câu LLMOps theo stem,options,answer vàexplanation. Ghi **38 quyết định cặp trong bank,18 cross-bank vàhai lần chốt scope cũ**. Tổng hiện có **320/350 câu được lập profile**,còn30 câu Graph. Không sửa câu hiện hành,ID hoặc bài giảng;chưa seed/deploy.

Thêm **10 target LLMOps11/13/17/23/28/36/39/41/42/44**,nâng tổng target mới ngoài71 đề đã viết lên **27**. Các target này chưa có nháp thay đầy đủ hoặc proposedID mới. Hai scope links về manifest/snapshot đã chốt distinct;còn **hai links đang mở**:SQL31↔LLM25 vàAgents28↔LLM27.

## Mười target mới

| Target | Canonical trong projection đề nghị giữ | Thao tác đang lặp |
|---|---|---|
| Ops11 | RAG11 | Cập nhật incremental/add/delete changed chunks thay re-embed toàn kho;100k/fewhundred chưa tạo phép tính hoặc event oracle mới |
| Ops13 | RAG6 | Cưỡng chế ACL ở backend thay prompt;salary leak chưa có trace để chứng minh root cause riêng |
| Ops17 | Ops50 | Chọn bằng chứng portfolio có eval/metrics/errors thay slide/demo;chưa đọc artifact hoặc tính metric mới |
| Ops23 | Ops4 | Cùng rubric cụ thể,calibration với người vàverbosity-bias controls |
| Ops28 | RAG44 | Chọn coupled compatible versions khi chuyển release;rollback chưa có compatibility matrix riêng để kiểm |
| Ops36 | Safety30 | Bổ sung cases độc lập/đa dạng thay tăng row copies;các con số40/50 chưa phải phép đo weighting/coverage được chấm |
| Ops39 | Safety19 | Metadata logging có redaction/access/retention thay raw prompt hoặc tắt hết tín hiệu |
| Ops41 | Safety17 | Mở suite ra các trust boundaries retrieval/cache/tool/quyền;chưa có request/policy oracle mới |
| Ops42 | LLM34 | Ghi model/config,prompt,data vàtrace/version để tái chạy;resolved alias mới ở explanation |
| Ops44 | LLM29 đề xuất | Coverage/answered accuracy/success population đã có công thức vàdual-gate fixture ở LLM29 |

Canonical LLM29 trong bảng là **đề xuất chưa áp dụng** của projection71,không phải ngầm nhận câu live hiện hành đã đổi. Các ID live vẫn giữ nguyên. Các mục tiêu thay phải được kiểm với toàn bộ bank trước khi viết,không chỉ đổi tên tài nguyên hoặc thêm một con số không cần dùng để chọn đáp án.

Ops13 còn pending factual cũ về khẳng định root cause retrieval từ triệu chứng lộ dữ liệu. Nháp thay tương lai cần trace phân biệt retrieval/context/cache vàcó thể xử lý cả hai vấn đề trên **cùng một oldID**,không tính thành hai migration độc lập.

Ops23 trước là canonical cho cặp judge-bias trong review cũ. Đợt này đối chiếu rộng hơn với Ops4 cho thấy nội dung còn lặp. Giữ nguyên receipt/ledger lịch sử,ghi đề nghị canonical mới ở đây. Ops40 đã được thay giả định bằng bài tính win/tie nên không tái dùng kết luận trùng của stem cũ để gộp nó.

Giữ nội dung kiến thức trong bài giảng:phát hiện câu trùng không xóa coverage sync,privacy,bundle rollback hoặc logging. Hướng thay được ghi trong [JSON07](question-projected-kernel-decisions-07.json),nhưng chưa là đề hoàn chỉnh/native oracle hoặc approval.

## Hai scope về tái lập đã chốt

**Foundations18↔LLM34:giữ riêng.** Dependency lock tái tạo môi trường khác manifest prompt/model/config/dataset cho run. Env pin đúng nhưng prompt không ghi version vẫn không đối chiếu được run;run metadata đủ nhưng validator/dependency đổi không khóa vẫn có thể đổi hành vi. Cùng từversion không làm hai artifact thành cùng một kỹ năng.

**LLM34↔RAG31:giữ riêng.** Run manifest khác snapshot cố định dữ liệu retrieval. Ghi đúng query/config nhưng index live bị mutate sau alias vẫn cần snapshot;index snapshot đúng chưa tự khóa prompt/runtime. Foundations18 là context member của cụm ở ghi chú RAG31,trước đó chưa có scope pair trực tiếp Foundations18/RAG31. Recorder v6 giữ rõ điều này,không tạo thêm một “pair đã review trước” chỉ để đóng cụm.

Hai quyết định scope mới có tham chiếu/hash payload vàverdict cũ,không sửa ngược receipt02–03. Chúng là hai sự kiện chốt cặp đã được tính trước,không cộng thành hai unique pairs mới. Cùng scope SQL32/Safety6 đã chốt ởđợt05,hiện có ba sự kiện resolution lịch sử.

Ops42 không được giữ riêng chỉ vì có câu chuyện provider tự đổi backend:đáp án hiện hành vẫn liệt kê cùng manifest fields. Muốn kiểm resolved alias cần response/manifest cụ thể vàgiới hạn provider không expose version,không chỉ thêm một chi tiết vào explanation.

## Các cặp có thao tác riêng cần giữ

| Cặp | Ranh giới được kiểm |
|---|---|
| Ops1/21 | Chạy regression old/new khác positive control tiêm lỗi có kiểm soát để suite thực sự fail |
| Ops3/4 | Perturbation đảo vị trí cùng A/B khác bundle rubric/calibration/verbosity controls |
| Ops4/29 | Lời khuyên calibration khác tínhPo/Pe/kappa từ contingency counts |
| Ops5/43 | Công thức chi phí mọi attempts/success khác phân loại charged/quote/unknown trong ledger |
| Ops6/20 | Layout prefix có thể cache khác tính write/read break-evenN3 theo giá giả |
| Ops7/19 | Critical path của một task song song khác percentile trên population requests |
| Ops18/22 | Outcome-selected sample thiếu mẫu số toàn hệ khác missing required spans khi đã biết20 task |
| Ops24/45 | Elapsed TTL clock khác invalidation/versioning output khi rollback |
| Ops31/35 | Tính target-mix standardization trên quan sát khác thiết kế canary assignment/so strata |
| Ops33/18 | Context còn hợp lệ dù khôngrecord/export khác selection bias của tập trace được giữ |
| Ops37/Agents47 | Queue/concurrency/backpressure khác syncIO làm nghẽn event loop vàoffload thread |
| Ops50/LLM34 | Oracle/percase outputs/rubric để audit metric claim khác ghi run configuration metadata |

Giữ Ops12 riêng LLM10 vàRAG32:shape mismatch,encoder-space compatibility vàrole query/document làcác invariant khác nhau. Cùng chiều chưa chứng minh cùngspace;query role sai trong encoder cố định không bắt buộc rebuild document vectors vốn đúng.

Giữ Ops25 vềsmall-N tail estimate riêng Safety24 vềgiới hạn assurance của finite adversarial suite,nhưng không gọi câu25 làđã tính confidence interval. Giữ Ops32 riêng Foundations44 theo hai kênh lộ thông tin:test-score được dùng tune nhiều lần khác prompt-example exposure. Tuy nhiên trùng đoạn nguồn trongRAG không tự chứng minh leaked answer;phải rà query/example/answer channel thực,tránh gán mọi evidence overlap thành contamination.

Các lý do thủ công chi tiết nằm trong JSON,không dùng tên kernel khác nhau để tự gán distinct.

## Phạm vi factual vàthực hành

Ops15 dùng contract complete-through giả định trên manifest partition,không suy mọi watermark thực đều bảo đảm tuyệt đối xử lý xong. Ops20 dùng giá giả4/1so2 để tínhN3 hòa vốn;không phải giá provider.Ops38 yêu cầu ghiusage/rate/date theo lúc đo,đợt này không tra/công bố giá API thực.

Ops33 có config ParentBased/ALWAYS_ON vànative SDK fixture trước;đợt semantic này không chạy lại Collector/HTTP hoặc mọi SDKversion. Ops46 chỉ generator local vàcase-order reproducibility,không biến seed thành bảo đảm model API hoặc concurrentI/O tái lập bitwise. Không dùng review projection để nhận đã đo billing,production latency hoặc model quality mới.

## Bằng chứng vàviệc còn lại

[Receipt07](practice/runtime-evidence/question-projected-kernel-review-07/review.json) bind profile50 câu,38 cặp trong bank và18 cross-bank với inventory350 câu/hash71 proposal không đổi. Tổng bảy đợt có **213 cặp trong bank +70 cross-bank =283 cặp duy nhất được ghi riêng**. Các scope resolutions là sự kiện đọc lại cặp cũ,không cộng vào unique pair count.

50 profile mới không chồng270 profile trước. Recorder giữ các helper/receipt cũ vàkiểm hash,tham chiếu,độ phủ khai báo;không tự chứng minh verdict ngữ nghĩa hoặc so mọi pair chưa đọc.`automatic_semantic_decisions=0`;full-pair/full-track/fully duplicate-free vẫn false.

`validate`,`content:check`,Node350 live objects/71 proposed ID vàchuỗi teaching cần đạt khi chốt. Còn30 câu Graph cần profile,27 target mới chưa có nháp,hai scope links mở,quota difficulty,giờ/mốc học,runtime filtering vàcác quyết định ID chưa duyệt. Goal vẫn giữ nguyên phạm vi,chưa hoàn tất.

## Profile50 câu

<!-- Generated from authored profiles, not an automatic semantic verdict. -->

| # | Kernel | Assessed operation |
|---|---|---|
| 1 | controlled-prompt-regression-comparison | Chạyold/new trêncùnggoldenset/rubric/slices vàgiữtestkín |
| 2 | generation-packing-diagnosis-after-retrieval-hit | Kiểmcontextcuối/generation khiretrieverđãcóevidence nhưnganswer sai |
| 3 | judge-position-bias-order-perturbation | ĐảovịtríA/Bvớicùngnộidungđểkiểmpreferenceđitheoposition |
| 4 | judge-rubric-calibration-bias-controls | Chọnrubricrõ/nhãnngười/verbositycontrol,khôngtinsame/differentmodeltựhếtbias |
| 5 | cost-per-task-success-trace-accounting | Phânrãphí mọiattempts vàsốtaskđạtrubric thaytokensaggregate |
| 6 | provider-prefix-cache-layout | Đặtstableprefixtrướcphầnbiếnđổikhinhàcungcấphỗtrợpromptcache |
| 7 | parallel-span-critical-path-calculation | Tính40+max70/60+40=150ms,khôngsumchild210ms |
| 8 | execution-trace-evidence-fields | Ghépsteps/chunkIDs/promptsafe/usage/latency/versions đểlầnlỗiruntime |
| 9 | outbound-field-policy-exact-approval-binding | Chặnpayloadthêmemail/phone dùrecipient/purposeđúng vìpolicyvàapprovalexactrequestfail |
| 10 | guardrail-FP-FN-evaluation-policy | ĐoFPtrênbenign/FNtrênattack vàđiềuchỉnhthresholdtheocosterror |
| 11 | incremental-ingestion-update-delete-controls | Lặplạiupdatedoc/newchunk/deleteold thayreembedtoànkho,cùngRAG11multiingest |
| 12 | same-dimension-not-encoder-compatibility | Kiểmencodercontract dùcùngshape,nếukhôngtươngthíchtạoindexmới/vectorsmới |
| 13 | backend-resource-read-ACL-enforcement | LặpgắnmetadataACL/lọcretrievalthayprompt,yêucầutraceđểkhẳngđịnhrootcause |
| 14 | embedding-PII-lifecycle-control-bundle | Kếthợpminimizebeforeembed/bảovệvectorstore/lineagexóavớidữliệunhạycảm |
| 15 | manifest-partition-complete-through | Kiểmđủpartitionmarkers vàtínhmin100/80=80,khôngđểSQLMINbỏmissing |
| 16 | DE-foundations-to-AI-skill-transfer | Nhậnpipeline/grain/quality/freshness/rights làlợithếDEchoAI,khôngthayeval |
| 17 | auditable-eval-portfolio-evidence | Chọndựáncóeval/metrics/errors,bằngchứngcùngO50nhưngchưađòiđọcartifact |
| 18 | outcome-selected-trace-population-bias | Khôngsuy6success/retainedtracesthành100%hệthốngkhimẫusốfailedbịlọc |
| 19 | latency-percentile-definition | Nhậnp95khácmean/min/accuracy,theocáchquantileđãchốt |
| 20 | cache-write-read-break-even-calculation | TínhN+3≤2N nêntối thiểuN3đểcachekhôngđắthơn |
| 21 | mutation-positive-control-for-regression | Tiêmlỗicókiểmsoáttrêncopy/fixtuređểxácnhậnsuitefailđúngtiêuchí |
| 22 | required-span-coverage-calculation | Tính15/20=75%đủrequiredspan,khôngrootspanthànhtấtcảcoverage |
| 23 | judge-rubric-calibration-bias-controls | Judgeưuáicâudàivẫnchọnrubric/nhãnngười/verbosityanalysis,cùngbundle4 |
| 24 | monotonic-local-cache-TTL | Tính31−20=11>TTL10 dùwallclocklùi990,strictdeadline30miss |
| 25 | tail-estimate-small-sample-scope | BáoN3/phươngphápvàđotảiđạidiện,khôngclaimstableproductionp95 |
| 26 | feedback-to-gold-oracle-admission-review | Ràlabel/rights/coverage trướcnhậpfeedbackthànhgold,khôngtinnhiềulike |
| 27 | prompt-cost-quality-hard-constraint-decision | Khôngchọnít tokenkhicorrectness90→70vi phạmqualityconstraint |
| 28 | compatible-artifact-transition-bundle | Rollbackcũngcầnbundleversionscoupled,chưa cho compatibilitymatrix khácRAG44 |
| 29 | rater-marginal-adjusted-kappa-calculation | TínhPo.9/Pe.82/kappa4/9 vàkhôngcoiagreementlàtruth |
| 30 | retry-tail-latency-investigation | Điềutraphânbốretry/backoff/queue/timeoutkhimeangiảmnhưngp95tăng |
| 31 | target-slice-mix-standardization | TínhA50%,B67.5%theoweights50/50dùobservedpooledreverse |
| 32 | prompt-example-test-contamination-channel | Ràdirectexample/sourceoverlap vàgroupheldout,khôngcoimọiretrievalsourceoverlapđềuinvalid |
| 33 | OTel-unsampled-valid-context-propagation | GiữtraceID/traceparent00khôngrecord/exportdướiParentBasedremoteunsampled |
| 34 | data-pipeline-change-error-diagnosis | Khierrorđổinhưngprompt/modelkhôngđổi,đối chiếusource/parser/index/cacheversions/slices |
| 35 | representative-canary-assignment-design | Chiatảiđạidiện/soequivalentslices,khôngsoeasycanaryvớihardbaseline |
| 36 | independent-coverage-not-repeated-rows | 50casecó40copyvẫncầnmẫuđộclập/coverage,chưađòitínhweight/uniqueoraclekhácS30 |
| 37 | bounded-concurrency-backpressure-cancellation | Giớihạnworker/queue/backpressurevàcleanupkhidependencytreogiữtài nguyên |
| 38 | usage-rate-time-provenance-separation | Táchusagevớirate/ngày/nguồnđểđốisoátphí,khôngđóngcứnggiácũ |
| 39 | controlled-minimized-debug-logging | Lặplogmetadata/redact/quyềnthayrawhoặctắtheếtsignals,cùngSafety19 |
| 40 | paired-win-tie-score-calculation | Tính(2+0.5×3)/6=7/12,khôngtựloạities/suyreleaseđủ |
| 41 | trust-boundary-safety-suite-coverage | SuitechỉschemasaiACLvẫncầnthêmretrieval/cache/toolquyền,cùngS17boundarycoverage |
| 42 | eval-run-manifest-recording | Nhắclạimodel/config,prompt,data,traceatmeasurement,chưa yêu cầuđọcresolvedalias/manifestkhácL34 |
| 43 | billing-known-unknown-chargeability-ledger | Tổngknown6/2success=3nhưngC1unknownkhônglàfinaltotal,khôngcộngquote5 |
| 44 | coverage-answered-success-population-reporting | Lặpcoverage/abstention/wholesetmetrics,chưa cóoraclenoanswercaseđểtínhkhácL29 |
| 45 | release-response-cache-version-invalidation | Rollbackphảikiểm/invalidatecacheoutputbảnbịlỗi,chứkhôngchỉđổiprompt |
| 46 | case-ID-scoped-RNG-reproducibility | SharedRNGseed7gắndrawtheoposition;percaseidentityseedgiảmorderdependence |
| 47 | label-anchoring-blind-relabel-probe | Chấmmùsamplekhiuserđổilabelsaukhiđãthấyoutput,giữlineagebấtđồng |
| 48 | controlled-latency-workload-comparison | Cốđịnhbatch/concurrency/warmup/cacheđểkhôngquyconfoundingloadchomodel |
| 49 | unlabeled-drift-proxy-alert-scope | Dùnginput/proxyalertđểlấymẫuverifylabels,khôngcoidistributionshiftlàaccuracydropchắcchắn |
| 50 | auditable-eval-portfolio-evidence | Yêucầuevalinputs/version/percaseresults/rubricchứkhôngchỉaccuracy85/ảnhUI |
