# Review kỹ năng RAG sau khi ghép giả định 71 đề xuất

Đã đọc đủ50 câu RAG, gồm stem/options/answer/explanation, trong projection350 câu. Ghi **31 quyết định cặp trong bank** và **10 cặp với foundations/LLM**. Cộng hai đợt trước có **140/350 câu được lập profile**, còn210 câu chưa có profile trong lượt rà này. Không suy từ140 profile rằng đã so mọi cặp; riêng50 câu RAG có1.225 cặp có thể so.

Kết quả: thêm **4 target RAG20/26/28/37**, đưa tổng target mới ngoài71 đề đã viết lên **8**. Chưa có đề thay đầy đủ hoặc proposed ID mới cho tám target. Một liên kết scope mới RAG31↔LLM34 được ghép với liên kết LLM34↔foundations18 đang mở; đây là hai liên kết trong cùng cụm manifest/snapshot cần đối chiếu LLMOps, không tự gọi hai duplicate chắc chắn.

Không sửa ngân hàng, ID hoặc bài giảng, chưa seed/deploy. Bản quyết định RAG đã lưu khi tạm dừng nay được kiểm và gắn với inventory nguyên vẹn; không chạy lại các batch viết nội dung cũ.

## Bốn target mới

| Canonical đề nghị giữ | Target | Thao tác đang trùng | Định hướng cần kiểm trước khi viết câu mới |
|---|---|---|---|
| RAG14 | RAG20 | Cùng tổ hợp coi nguồn là dữ liệu không tin cậy, hạn chế quyền/tool và kiểm nguồn/đầu ra | Cho attack trace, gate và effect counter để xác định lớp chặn trước I/O, thay chỉ chọn danh sách mitigation |
| RAG33 | RAG26 | Định nghĩa tombstone đã nêu nguồn xóa cần lan truyền; chưa có event/version để xử lý riêng | Cho upsert/tombstone đến lệch thứ tự và oracle chống hồi sinh dữ liệu; phải so với Ops/agents trước |
| RAG8 | RAG28 | Cùng quan hệ claim phải có context/citation hỗ trợ;28 chưa cho quote/claim để đối chiếu | Cho bằng chứng chứa điều kiện/ngoại lệ và yêu cầu kiểm support cụ thể, khác kiểm offset |
| RAG27 | RAG37 | Hit có ít nhất một nguồn không đồng nghĩa đủ mọi nguồn;37 chưa buộc tính recall trong đáp án | Cho chunk→source mapping và gold IDs để tính source coverage khi nhiều chunk lặp cùng nguồn |

RAG20 là multi-select nhưng các lựa chọn đúng vẫn lặp biện pháp có trong đáp án RAG14; không có trace/policy mới để chấm một thao tác khác. Không xem mọi multi-select là trùng: phải đọc nội dung mà từng lựa chọn thực sự kiểm.

RAG26 được đề nghị thay, giữRAG33 để không đảo canonical deletion-propagation đã dùng trong ledger42 trước. Định nghĩa tombstone vẫn giữ ở bài giảng/deck; không cần hai câu cùng dẫn đến hành động lan truyền xóa chỉ bằng thay cách kể. Phương án này chưa áp dụng vào nội dung.

RAG28 trước là canonical của một cặp trong review cũ; đợt này đối chiếu thêm RAG8 cho thấy còn trùng rộng hơn. Giữ nguyên receipt/ledger cũ như lịch sử, ghi đề nghị canonical mới tại đây thay sửa ngược bằng chứng. Coverage citation vẫn có RAG45, đề xuất Safety20 và bài giảng; thay câu khẩu quyết không xóa thực hành citation.

ỞRAG37, recall1/2 chỉ nằm trong explanation. Người học không cần tính số đó để chọn “hit1 chưa đủ mọi nguồn”; vì vậy số2 trong stem chưa tạo phép tính được chấm. Câu mới phải có đáp án buộc thực hiện bước thêm, không chỉ chuyển một con số vào lời giải.

Các định hướng mới mới là mục tiêu, chưa có oracle/đề đầy đủ hoặc approval. Chưa cộng vào số71 đề đã kiểm, không tự nâng difficulty để bù quota.

## Những cặp giữ riêng

| Cặp | Khác biệt cần bảo toàn |
|---|---|
| RAG4/43 | Nhận tên RRF khác tính contribution theo từng ID/rank để ra5/6 |
| RAG10/41 | Graded nDCG/ideal order khác tính trung bình reciprocal rank với cutoff/no-hit |
| RAG30/49 | Nhận context packing khác chọn subsetB+C tối ưu claim coverage trong budget8 |
| RAG37/46 | Câu37 đang lặp Hit definition;46 có hai oracle exact-neighbor/relevance và phải tính hai mẫu số/giao khác nhau |
| RAG5/39 | Cải thiện thứ tự trong candidate pool khác giảm pool khi vượt tail-latency budget và kiểm trade-off |
| RAG6/34/42 | Điểm áp quyền, principal provenance và resource-ACL provenance là ba ranh giới; đúng một chưa làm hai phần còn lại đúng |
| RAG29/35 | Quarantine state khác phát hiện silent parser loss dù vẫn tạo được chunk |
| RAG31/44 | Cố định input eval khác điều phối routing/release cặp encoder/index và rollback tương thích |
| RAG32/LLM10 | Role query/document sai trong cùng encoder contract khác mismatch encoder/chiều; không phải mọi lỗi đều cần rebuild docs |
| RAG50/LLM9 | Validity finite/dimension/norm của input khác exact dot/cosine equivalence dưới norm1 |

Giữ essayRAG22: rubric yêu cầu tổng hợp golden set, đo tách stage, thứ tự thử, trade-off và rủi ro thành một thiết kế có lý do. Nó dùng chung prerequisite với các câu đơn nhưng thao tác tích hợp và rubric khác; không coi mọi chủ đề chung trong essay là duplicate.

Toàn bộ31 quyết định trong bank và10 cross-bank có lý do trong [JSON quyết định03](question-projected-kernel-decisions-03.json), cùng payload câu trong receipt. Không suy distinct chỉ vì đặt hai tên kernel khác nhau.

## Scope và factual cần giữ đúng giới hạn

RAG31 hỏi lợi ích index snapshot để cố định retrieval inputs. LLM34 chọn prompt/config/dataset version;foundations18 hỏi dependency version. Chúng cùng họ reproducibility nhưng mức granularity khác. Đã ghi scope-review, cần đọc với LLMOps trước khi chọn canonical hoặc target; chưa gán duplicate chắc chắn chỉ từ chữversion/snapshot.

Đối chiếu [README pgvector chính thức](https://github.com/pgvector/pgvector#hnsw) trong lần đọc05-12-2026 vẫn ghi HNSW `vector` tới2.000 chiều và `halfvec` tới4.000, tách khỏi khả năng lưu kiểu vector. Phần [iterative scans](https://github.com/pgvector/pgvector#iterative-index-scans) mô tả approximate filtering có thể thiếu LIMIT và hỗ trợ quét thêm có giới hạn từ0.8.0. Đây là kiểm tài liệu tại thời điểm đọc cho RAG16/17, **không chạy Postgres/pgvector hoặc index3072 ở đợt này**, không coi số liệu version là sự thật vĩnh viễn.

RAG15 chỉ chọn ứng viên theo Postgres/JOIN có sẵn;200nghìn chunk không tự chứng minh RAM/recall/concurrency/cost đạt. RAG18 cũng không chứng minh managed vector endpoint kế thừa mọi ACL/RLS/CLS chỉ vì nguồn là bảng governed. Đợt semantic này không gọi cloud endpoint hoặc nghiệm thu quyền end-to-end của dịch vụ đó.

## Bằng chứng, số lượng và việc còn lại

[Receipt03](practice/runtime-evidence/question-projected-kernel-review-03/review.json) kiểm hash8 file câu hỏi và11 file nháp so projection71; inventory350 câu giữ nguyên. Recorder mới v3 giữ các script/receipt01–02 và kiểm cả pair keys lịch sử để không đếm một cặp hai lần. Profile50 RAG không chồng90 profile trước.

Tổng ba đợt có **84 quyết định cặp trong bank +20 cross-bank =104 cặp duy nhất được ghi riêng**, còn độ phủ toàn bộ pair audit chưa hoàn tất. Các con số này nói về projection71 hiện tại, không tự cộng với các cặp câu gốc đã review trước vì một số payload đã khác. Script chỉ kiểm binding, tham chiếu và độ phủ khai báo;semantic verdict vẫn là quyết định đọc thủ công, không tự được chứng minh bởi hash/label hoặc số lượng pair.

`validate`, `content:check`, kiểm Node350 live objects/71 proposed ID và chuỗi16 teaching transitions cần đạt khi chốt đợt. Bốn target mới ở đây chưa có proposed ID, cùng bốn target foundations/LLM trước thành tám mục chờ phương án. Còn210 câu cần profile và các cặp chưa được đối chiếu. Quota difficulty, thời lượng/mốc học, runtime filtering, card/factual-stem approvals và review các track chưa xong vẫn còn trong goal. Full-track/fully duplicate-free giữ false.

## Profile50 câu

<!-- Generated from authored profiles, not an automatic semantic verdict. -->

| # | Kernel | Assessed operation |
|---|---|---|
| 1 | dense-RAG-stage-order | Sắp ingest/chunk/embed/index vàretrieve/augment/generate theo pipeline đã học |
| 2 | structure-aware-QA-chunk-boundary | Giữ đơn vị Q&A vàoverlap phù hợp khi chunk cắt đôi |
| 3 | lexical-hybrid-for-exact-code | Chọn thành phần lexical cho mã lỗi thay chỉdense semantic |
| 4 | RRF-rank-fusion-identification | Nhận fusion dựa rank khi hai thang score khác nhau |
| 5 | rerank-existing-candidate-pool | Rerank khi chunk đúng đã có trong pool nhưng ởhạng20–40 |
| 6 | backend-ACL-enforcement-at-retrieval | Áp filter quyền trước nội dung vượt ranh giới,không giao model tựquyết |
| 7 | retrieval-versus-generation-bottleneck | Dựa recall thấp/answer khi cóevidence cao đểưu tiên chẩn đoán retrieval |
| 8 | claim-context-support | Nhận số liệu không được context hỗ trợ làmfaithfulness thấp |
| 9 | answer-relevance-versus-faithfulness | Nhận bám nguồn nhưng lạc câu hỏi làrelevance thấp |
| 10 | graded-nDCG-versus-first-hit-MRR | Tính graded DCG/IDCG đểphân biệt thứtự H/L dùMRR đều1 |
| 11 | ingestion-control-combination | Chọn metadata,quality vàincremental add/update/delete trong ingest |
| 12 | freshness-lineage-diagnosis | Kiểm source/index/cache lineage khi trảgiá cũ sau nguồn cập nhật |
| 13 | no-answer-evidence-sufficiency | Thiết kếabstention cóeval khi topk không cóevidence phùhợp |
| 14 | indirect-injection-policy-combination | Nhận indirect injection vàgiữ trustboundary/leastpriv/backend control |
| 15 | vector-store-fit-existing-Postgres-JOIN | Chọn pgvector làmứng viên khởi đầu theohệ Postgres/JOIN đã có,không hứa benchmark |
| 16 | filtered-ANN-candidate-shortfall | Nhận approximate scan/filter cóthểthiếu LIMIT vàhướng scan thêm theo workload |
| 17 | pgvector-HNSW-index-type-dimension-limit | Phân biệt giới hạn index vector/halfvec vớikhả năng lưu vector |
| 18 | lakehouse-managed-index-sync-choice | Cân nhắc index sync từbảng đểgiảm tựviết sync,không suy ACL kếthừa |
| 19 | large-chunk-topic-dilution-hypothesis | Nêu giảthuyết chunk nhiều chủđề kém khớp,không kếtluận từkích thước |
| 20 | indirect-injection-policy-combination | Chọn lại trustboundary/leastpriv/source-output controls,không cóattack trace đểkiểm thêm |
| 21 | BM25-term-identification | Gọi tên hàm lexical dựa TF/rarity làBM25 |
| 22 | RAG-diagnostic-system-design | Tổng hợp golden set/metric/thứtựthử/tradeoff/risk thành thiết kếngắn theo rubric |
| 23 | stable-source-identity | Nhận source_id ổnđịnh thay vịtríindex hoặcscore |
| 24 | source-version-identity | Phân biệt revision của cùng nguồn qua cập nhật |
| 25 | ingestion-state-manifest | Nhận manifest gồmnguồn/version vàtrạngthái xửlý đểđối soát |
| 26 | deletion-derivative-propagation | Định nghĩa tombstone bằng nguồn đãxóa cầnlan truyền,không cho event/version đểthao tác khác |
| 27 | any-hit-not-all-relevant | Hit@5 làcó ít nhấtmột relevant source,không phảithu đủmọi source |
| 28 | claim-context-support | Chọn citation phải hỗtrợclaim cụthể,không cóspan/claim đểđối chiếu riêng |
| 29 | ingest-quarantine-state | Giữtài liệu lỗi cótrạngthái thayâm thầm coiđã nạp |
| 30 | context-packing-definition | Nhận chọn/sắp bằngchứng trong tokenbudget,giữprovenance/quyền |
| 31 | frozen-index-eval-input | Nhận snapshot cốđịnh dữliệu retrieval đểso config;scope cầnđối chiếu manifest eval |
| 32 | encoder-query-document-role-contract | Sửaquery role theoencoder contract màkhông tựrebuild document index đangđúng |
| 33 | deletion-derivative-propagation | Xóa lantruyền tới cache/index khi nguồn gốcđã xóa,giữcanonical cũ |
| 34 | principal-identity-provenance | Lấy principal đãxác thực thay tenant_id trongprompt |
| 35 | parser-source-content-coverage | Kiểm parser bỏbảng trước yêu cầu model suy từevidence thiếu |
| 36 | context-source-deduplication | Loại bảnsaogầntrùng theosource/version/span trướcpacking,giữprovenance |
| 37 | any-hit-not-all-relevant | Hit1 khicần2 nguồn chưabảo đảm đủ,không yêu cầu tính recall trongđáp án |
| 38 | end-to-end-quality-over-hit-only | So generation quality/budget trêncùng eval khi hit tăngnhưng đápán kém |
| 39 | rerank-pool-latency-quality-tradeoff | Thử giảm pool khi p95 vượtbudget,đo lạiqua quality/latency |
| 40 | content-hash-not-filename-hash | Dùng contentfingerprint theo contract thayhash tênfile đểphát hiện nội dungđổi |
| 41 | MRR-cutoff-numeric-aggregation | Tính(1+1/2+0)/3,giữ nohit trongmẫu số |
| 42 | resource-ACL-metadata-provenance | Gán resourceACL từnguồn quyềntin cậy,không tinbody upload |
| 43 | RRF-numeric-rank-aggregation | Cộng theoID/từngrank đểB đạt5/6 vàđứngđầu |
| 44 | compatible-index-blue-green-release | Build/eval/chuyển routing index mới cùng encoder,giữrollback tươngthích |
| 45 | citation-codepoint-offset-extraction | Dùngspan Python codepoint3:6 đểlấy A12,không cắtbyte cùngchỉ số |
| 46 | ANN-neighbor-versus-relevance-recall | Tínhgiao exact3 vàoracle relevance2,tách1/3 với1 |
| 47 | pooled-nearest-rank-percentile | Gộp200 request rồi lấy rank190,không trungbình percentile batch |
| 48 | freshness-reporting-contract | Báo source/indexversion vàlag đãđo,không gánngày UI mới thànhfreshness |
| 49 | budgeted-claim-coverage-packing | Chọn tậpB+C cost8 phủ2 claim thaygreedy scoreA |
| 50 | cosine-input-validity-guard | Chặn nonfinite/zero-norm nhưnggiữorthogonal vector cóscore0 hợp lệ |
