# Review 30 câu Graph — hoàn tất profile từng câu của projection

Đã đọc đủ stem, options, answer và explanation của 30 câu Graph, gồm ba đề xuất chưa áp dụng Graph14/24/27. Toàn bộ **350/350 câu trong projection 71 đề xuất đã có profile thủ công**. Ghi thêm **28 cặp trong bank và 16 cặp cross-bank**; cộng tám đợt là **241 + 86 = 327 cặp duy nhất**. Đây không phải tuyên bố đã đối chiếu hết 61.075 cặp hoặc hết trùng ý.

GraphRAG/Cypher vẫn **tùy chọn**, không đưa vào điều kiện qua bậc bắt buộc. Lô này không đổi bài giảng, YAML câu hỏi, ID hoặc 71 nháp hiện có; không seed/deploy. Đợt phát hành riêng `bbfed04` đã cập nhật 14 bài library, không áp dụng các quyết định câu hỏi trong báo cáo này.

## Chín câu đề nghị thay

| Target Graph | Canonical đề nghị giữ | Vì sao đang lặp | Mục tiêu bài thay, chưa viết nháp |
|---|---|---|---|
| 7 | Ops5 | Cùng đo usage/call/retry/cost theo trace; chỉ thay tên stage | Tính phí theo billable invocation, tránh cộng trùng parent/child spans |
| 8 | Graph1; phần global đã có Graph6 | Lặp chọn workload multihop/toàn corpus đáng dùng graph | Tính tập node theo hướng/type/seed cụ thể, khác đếm path của14 |
| 16 | SQL7 | Cùng binding value, không phải macro identifier hay cơ chế cấp quyền | Tính kết quả Cypher predicate với list/null, không chỉ nhận tên binding |
| 18 | Graph28 | Cùng baseline trước thêm graph;10/10 không tạo thao tác mới | Chọn phương án khả thi từ bảng workload, p95, phí và freshness |
| 20 | Graph11 | Đáp án vẫn là entity resolution bằng ID/ngữ cảnh/nguồn | Tính cạnh phải chuyển sau tách thực thể bị false merge |
| 23 | RAG6 | Cùng áp quyền backend tới dữ liệu dẫn xuất | Kiểm đủ transitive source lineage trước áp policy |
| 25 | RAG11 | Cùng stable ID/version/upsert/delete trong ingest | Kiểm transaction retry/uniqueness và cardinality từ Cypher cụ thể |
| 26 | RAG33 | Cùng lan truyền xóa tới report/citation/cache | Tính tập invalidate từ dependency DAG và nguồn bị xóa |
| 29 | Safety24 | Cùng chỉ kết luận trong phạm vi bộ hữu hạn | Tính edge precision/recall với tuple direction/time và gold rõ ràng |

**False merge và false split là hai lỗi dữ liệu khác nhau.** Đề nghị thay Graph20 vì thao tác được chấm hiện vẫn chỉ chọn cùng biện pháp tổng quát như11. Bài thay phải buộc người học tách identity và chuyển đúng cạnh; không chỉ đổi “merge” thành “split”.

Các mục tiêu mới phải được đối chiếu lại với toàn bộ projection trước khi viết. Đặc biệt tránh biến Graph23 và26 cùng thành một bài duyệt DAG; một bài cần kiểm chứng lineage đầu vào, bài còn lại tính invalidation closure. Cost oracle của7 phải khác ledger phí chưa biết củaOps43. Các mục tiêu trong bảng chưa có đề bài/options/explanation/ID mới và chưa được tính thành nháp đã hoàn thiện.

Tổng target mới ngoài71 đề đã viết tăng **27→36**, trong đó chín target đợt này thuộc phần tùy chọn. Chưa có quyết định đổi ID được duyệt cho các target đó.

## Các cặp giữ riêng và lý do

- Graph4 đọc hướng/độ dài path; Graph14 có fixture hai path cùng đích và chấm số hàng trước/sau DISTINCT. Nhận tập node có đường đi không tự trả lời được cardinality.
- Graph13 giới hạn type/hướng phù hợp câu hỏi; Graph17 giới hạn work traversal. Đúng type vẫn có thể mở rộng quá nhiều đường, còn budget nhỏ không làm query sai type thành đúng.
- Graph2 đặt thuộc tính của quan hệ; Graph21 mô hình hóa khoảng hiệu lực/as-of. Đặt `since` đúng chỗ chưa giải quyết quan hệ đã hết hiệu lực.
- Graph15 kiểm edge có nguồn hỗ trợ; Graph30 kiểm source→summary và summary→answer. Answer có thể trung thành với summary đã bịa; provenance của input cũng không tự bảo đảm summary giữ đủ điều kiện thời gian.
- Graph22 kiểm parity thông tin khả dụng giữa hai hệ. Cùng câu hỏi/golden set nhưng một prompt được cấp thêm tên cạnh vẫn là phép so lệch.
- Graph27 xử lý nhãn blank node cục bộ; chuẩn hóa chuỗi identifier không cho phép hợp hai nhãn `b0` từ tài liệu độc lập. Không suy hai blank nodes phải là hai người khác nhau ngoài đời.

Mỗi verdict và payload câu hỏi được bind trong [manual-adjudications](practice/runtime-evidence/question-projected-kernel-review-08/manual-adjudications.json). Tên kernel khác nhau hoặc SHA khác nhau không được dùng làm bằng chứng ngữ nghĩa tự động.

## Đối chiếu nguồn và giới hạn thực hành

Ngữ nghĩa dynamic property access được đối chiếu với [Neo4j node/relationship operators](https://neo4j.com/docs/cypher-manual/current/expressions/node-relationship-operators/), path với [variable-length patterns](https://neo4j.com/docs/cypher-manual/current/patterns/reference/variable-length-paths/). Không mô tả parameter là phép thay văn bản hoặc phủ nhận mọi dạng label/type động ở các phiên bản mới.

[Microsoft GraphRAG](https://microsoft.github.io/graphrag/) mô tả global search dựa trên community summaries; [schema outputs chính thức](https://github.com/microsoft/graphrag/blob/main/docs/index/outputs.md) mô tả hierarchy/community reports. Không biến đặc điểm của workflow này thành yêu cầu cho mọi hệ dùng graph để RAG.

Graph9/27 giữ phạm vi [W3C RDF1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/), đặc biệt scope nhãn blank node. Không suy kết luận của triple model1.1 sang mọi revision RDF hay RDF-star.

Lô này là review ngữ nghĩa, **không chạy lại Neo4j/RDFLib, extraction/report model hoặc benchmark GraphRAG**. Receipt native trước đã ghi các truy vấn Neo4j thật và RDFLib trong phạm vi fixture; không dùng chúng để chứng nhận chất lượng extraction, phân quyền production hoặc mọi phiên bản engine.

## Chưa hoàn tất

Còn hai scope links SQL31↔LLM25 vàAgents28↔LLM27 cần chốt. Cần viết/kiểm chứng bài thay cho36 target mới, duyệt các thay đổi ID, rà lại sau áp dụng, hoàn tất difficulty, giờ học/thực hành và liên kết mốc bậc. `full_track_review_complete` và `fully_duplicate_free` vẫn false.

Kiểm chốt lô: `validate`, `content:check`, đối chiếu350 câu live/71 proposed IDs và chuỗi16 đợt sửa bài giảng. Không thay receipt/hash cũ để làm kết quả đạt.

<!-- Generated from authored profiles, not an automatic semantic verdict. -->

| # | Kernel | Assessed operation |
|---|---|---|
| 1 | graph-workload-selection | Chọn traversal cho bài toán chuyển tiền nhiều bước, vẫn cần baseline quan hệ và workload thực. |
| 2 | relationship-attribute-placement | Đặt since lên quan hệ làm việc thay label hoặc node không nối. |
| 3 | RDF-interorganization-semantic-identifiers | Chọn RDF/SPARQL cho định danh và ontology dùng chung, không suy chuẩn tự bảo đảm chất lượng. |
| 4 | directed-bounded-path-pattern-semantics | Đọc hướng và khoảng độ dài của KNOWS*1..3 kết thúc tại Lan; không mặc định hàng duy nhất. |
| 5 | columnar-warehouse-for-dimensional-aggregation | Chọn warehouse SQL cho SUM theo tháng/khu vực thay chuyển toàn bộ sang graph. |
| 6 | community-report-global-query-design | Chọn community reports/global search cho câu toàn corpus, không bảo đảm mọi rủi ro đều được tìm thấy. |
| 7 | graph-stage-cost-attribution | Lặp phân rã usage/call/retry/cost theo trace, chưa cho số liệu stage để giải oracle mới. |
| 8 | graph-workload-selection | Nhận multihop/toàn corpus đáng thử graph; phần multihop lặp câu1, phần global đã có câu6. |
| 9 | RDF11-statement-annotation-model | Trong phạm vi triple RDF1.1, chọn reification/node bổ sung để mô tả confidence của statement. |
| 10 | GraphRAG-default-community-clustering | Nhận Hierarchical Leiden trong indexing mặc định của Microsoft GraphRAG, không áp cho mọi hệ graph RAG. |
| 11 | entity-resolution-identity-controls | Chọn ID/ngữ cảnh/nguồn cho false split; không gộp chỉ từ tên giống nhau. |
| 12 | Cypher-relationship-bracket-syntax | Nhận ngoặc vuông của relationship khác ngoặc tròn node và map property. |
| 13 | relationship-pattern-relevance-restriction | Giới hạn type/hướng/điều kiện để khớp đúng quan hệ được hỏi, không xóa cạnh khỏi dữ liệu. |
| 14 | Cypher-path-row-multiplicity-DISTINCT | Tính hai đường A-B-D/A-C-D tạo hai hàng D, DISTINCT còn một. |
| 15 | edge-claim-provenance-admission | Không coi cạnh không có nguồn đúng quan hệ là bằng chứng chỉ vì đã nằm trong graph. |
| 16 | Cypher-value-parameter-binding | Lặp binding value theo driver và tách quyền, cùng SQL7; chưa cho Cypher value semantics riêng. |
| 17 | traversal-resource-budget-controls | Chặn work traversal bằng depth/type/timeout/result budget thay giảm field hiển thị. |
| 18 | baseline-before-additional-graph-store | Lặp giữ baseline đơn giản đã phù hợp và chỉ thêm graph khi có bằng chứng, cùng câu28. |
| 19 | graph-extraction-temporal-slice-regression-diagnosis | Tách nhóm multihop/single-source và kiểm thông tin thời gian bị mất ở extraction, thay che regression bằng điểm tổng. |
| 20 | entity-resolution-identity-controls | False merge vẫn chọn chung entity resolution ID/ngữ cảnh/nguồn như11; chưa yêu cầu thực hiện phép tách hay chuyển cạnh. |
| 21 | relationship-business-effective-time-model | Mô hình hóa hiệu lực quan hệ theo thời gian và phân biệt hiện tại với as-of. |
| 22 | equal-available-information-for-system-comparison | Sửa lệch thông tin đầu vào khi chỉ graph nhận tên cạnh/đáp án từ prompt. |
| 23 | derived-report-authorization-enforcement | Lặp áp quyền tới summary/retrieval dẫn xuất, chưa tính permission/lineage oracle khác RAG6. |
| 24 | Cypher-static-versus-dynamic-property-value | Tính p.field=legacy và p[$field]=Lan khi parameter field=name. |
| 25 | graph-ingestion-stable-ID-derivative-lifecycle | Lặp stable ID, version/upsert và xóa dẫn xuất theo ingest contract RAG11. |
| 26 | deleted-source-derived-provenance-closure | Lặp xử lý report/citation/cache dẫn xuất khi nguồn bị xóa, cùng RAG33. |
| 27 | RDF11-blank-node-document-scope | Không đồng nhất hai blank node từ hai Turtle độc lập chỉ vì cùng nhãn b0. |
| 28 | baseline-before-additional-graph-store | So join/recursive CTE trên SQLite hiện có trước thêm graph store; quan hệ không tự đòi DB mới. |
| 29 | finite-graph-eval-not-universal-assurance | Lặp chỉ kết luận trong phạm vi tập đã đo; 90%/10 chưa là oracle tính toán hoặc kiểm ingest cụ thể. |
| 30 | summary-versus-answer-evidence-stage-gates | Kiểm no-answer/faithfulness cả summary lẫn answer; answer có thể trung thành với summary đã bịa. |
