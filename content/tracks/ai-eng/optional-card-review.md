# Review 25 thẻ graph/Cypher tùy chọn

Đã đọc và sửa back/example của `ai-graph-optional`, giữ front/deck/thứ tự/reading/tags/ID.
Đủ 324/324 thẻ curriculum hiện hành qua first pass chi tiết. **Không đồng nghĩa toàn track
đã nghiệm thu**: còn audit trùng ý, migration cũ, front/stem chờ duyệt và phạm vi thực hành
chưa kiểm đã ghi riêng. Phần này vẫn tùy chọn, không thêm vào cổng qua bậc bắt buộc.

## Sửa kiến thức chính

- Neo4j node có thể không có label hoặc nhiều label; property graph không có ràng buộc
  giống nhau ở mọi engine. Tên hiển thị không tự là định danh; nhiều cạnh/path có thể
  cho nhiều hàng cùng node, RETURN không tự DISTINCT/ORDER BY.
- RDF 1.1 có IRI, blank node và literal; sửa định nghĩa cũ bỏ sót hai loại sau.
  RDF graph là tập triple; lưu subclass triple không tự làm mọi truy vấn có RDFS/OWL entailment.
- Cypher WHERE với MATCH/OPTIONAL MATCH ràng buộc pattern, khác WHERE sau WITH.
  Parameter có khả năng dynamic property/label theo cú pháp/version; không áp nguyên
  tắc SQL về định danh thành cấm tuyệt đối cho mọi Cypher.
- Bounded traversal phải nêu đơn vị depth/path/candidate/output và ngân sách chạy.
  LIMIT một hàng tổng hợp vẫn có thể xử lý nhiều path. Kiểm quyền ở mọi node/cạnh,
  không chỉ hai endpoint; graph hợp schema vẫn có thể sai entity, phủ định hoặc thời gian.
- Graph là một lựa chọn mô hình, không bảo đảm thắng bảng. So SQL recursive CTE cùng
  semantics và quyền trước khi so latency/chi phí, không chọn baseline yếu.
- Microsoft GraphRAG standard pipeline là một implementation có config/biến thể,
  không định nghĩa mọi graph-based RAG. Community/report là dẫn xuất có thể sai,
  cần provenance và quyền; community cấu trúc không tự là ontology/chủ đề thật.

## Review từng thẻ

| Deck / thẻ | Front | Nhận xét nội dung cũ / sửa | Trường đổi |
|---|---|---|---|
| ai-graph-optional / 1 | Property graph | Sửa ngầm định node phải có một label; gắn ràng buộc hướng/type/property với Neo4j, không áp cho mọi mô hình graph. | back, example |
| ai-graph-optional / 2 | Node, relationship, property | Giữ ba thành phần, thêm định danh thay tên và ví dụ query chạy thật; bỏ dấu chấm ngoài pattern cũ dễ bị chép như query hoàn chỉnh. | back, example |
| ai-graph-optional / 3 | RDF triple | Sửa định nghĩa chỉ URI/IRI bỏ sót blank node/literal và không coi RDF tự có mọi suy luận RDFS/OWL; giới hạn rõ RDF 1.1. | back, example |
| ai-graph-optional / 4 | Property graph vs RDF | Bỏ phán đoán chung thân thiện/mạnh hơn; phân biệt mô hình dữ liệu, ngữ nghĩa và năng lực engine. | back, example |
| ai-graph-optional / 5 | Cypher MATCH | Giữ cú pháp, thêm bag/path multiplicity và không dùng tên làm identity; query được chạy trên Neo4j thật. | back, example |
| ai-graph-optional / 6 | Graph traversal | Bổ sung direction/cycle/path/node và ràng buộc cost; không biến pattern bound thành bảo đảm hiệu năng. | back, example |
| ai-graph-optional / 7 | Khi nào graph thắng bảng | Sửa tiền đề khẳng định graph thắng theo loại câu hỏi; front giữ để bảo vệ ID nhưng back trả lời có điều kiện. | back, example |
| ai-graph-optional / 8 | Knowledge graph cho RAG | Thêm chất lượng trích xuất, quyền mọi hop và hybrid; graph không tự trở thành nguồn đúng. | back, example |
| ai-graph-optional / 9 | GraphRAG (Microsoft) | Gắn standard pipeline với implementation/config, thêm biến thể thay mô tả mọi GraphRAG đều dùng cùng quy trình. | back, example |
| ai-graph-optional / 10 | Community detection (Leiden) | Bỏ ngầm định nhóm luôn nối chặt theo nghĩa nghiệp vụ hoặc hierarchy là kết quả bất biến; không nhận đã chạy Leiden khi chỉ đối chiếu tài liệu. | back, example |
| ai-graph-optional / 11 | Community report | Giữ vai trò report, thêm chất lượng/provenance/ACL và không hứa mỗi report tự làm nền đáng tin. | back, example |
| ai-graph-optional / 12 | GraphRAG local search | Bổ sung hỗn hợp nguồn và giới hạn pool/budget; local search không chỉ là duyệt graph hoặc bảo đảm đúng mọi câu entity. | back, example |
| ai-graph-optional / 13 | GraphRAG global search | Giữ so chi phí có điều kiện; thêm report/map-reduce và quyền trên dẫn xuất, không suy toàn kho đồng nghĩa mọi người thấy mọi nguồn. | back, example |
| ai-graph-optional / 14 | Chi phí GraphRAG so với vector RAG | Mở rộng scope/mẫu số và maintenance, giữ giá/call theo phép đo chứ không gắn con số cố định. | back, example |
| ai-graph-optional / 15 | Cypher WHERE | Sửa lỗi factual lọc trên mẫu đã match như xử lý hậu kỳ; thêm OPTIONAL MATCH/WITH để thấy khác biệt kết quả. | back, example |
| ai-graph-optional / 16 | Cypher RETURN | Thêm multiplicity/order và tối thiểu dữ liệu, không coi projection là permission enforcement. | back, example |
| ai-graph-optional / 17 | Cypher parameter | Bổ sung dynamic identifier/version: không khẳng định Cypher không thể parameterize label trong mọi phiên bản; ca tấn công chạy thật. | back, example |
| ai-graph-optional / 18 | Graph entity resolution | Bỏ gộp node trùng như luôn đúng; thêm name collision, false merge/split, scope và khả năng sửa sai. | back, example |
| ai-graph-optional / 19 | Edge provenance | Bổ sung assertion/version/span/revocation và không coi một source string là xác minh sự thật. | back, example |
| ai-graph-optional / 20 | Graph extraction error | Thêm lỗi phủ định/thời gian/cấu trúc; ví dụ không cần gọi model, không nhận đã đo extraction quality. | back, example |
| ai-graph-optional / 21 | Bounded traversal | Sửa depth hoặc số kết quả như đủ bound work; phân biệt output cap và execution/candidate budget. | back, example |
| ai-graph-optional / 22 | Graph schema | Thêm declared khác enforced và identity/version; không đồng nhất schema graph với ontology đúng hoặc quyền. | back, example |
| ai-graph-optional / 23 | Multi-hop question | Bổ sung composition không tự có tính bắc cầu và lỗi entity/time/permission; multi-hop không luôn cần graph DB. | back, example |
| ai-graph-optional / 24 | Graph maintenance cost | Thêm dẫn xuất/thu hồi và update churn; xóa một nguồn không luôn xóa mọi cạnh nếu còn bằng chứng nguồn khác. | back, example |
| ai-graph-optional / 25 | Graph retrieval baseline | Baseline có thể không dùng graph và phải tương đương semantics/ACL; không so tốc độ trên kết quả khác nhau. | back, example |

## Thực hành đã chạy

[Native receipt](practice/runtime-evidence/optional-card-review/native-references.json):
33 kiểm mới trên Neo4j Community 2026.10.2 qua Bolt loopback, RDFLib 7.6.0/SPARQL và SQLite:

- Node có hai label và node không label; cạnh WORKS_AT giữ since/source.
  Chạy query lấy trực tiếp từ ví dụ thẻ MATCH, relationship/property, traversal và parameter;
  ví dụ dạng câu có dấu chấm kết câu được tách khỏi query trước khi gửi driver.
- Hai cạnh WORKS_AT cho hai hàng A; DISTINCT cho một hàng. Đảo hướng không ra kết quả.
  OPTIONAL MATCH WHERE giữ Z/null; chuyển WHERE sang sau WITH loại hàng đó.
- Bind chuỗi tấn công vào name không đổi node; dynamic property và label chạy trên version này.
  Hai node cùng tên Lan có ID L1/L2 vẫn tách.
- Traversal 1–3 hop có cycle cho đa tập A,A,B,B,L1,L1. SQLite CTE cùng quy tắc không lặp
  relationship trong path trả đa tập giống hệt. Đây không chứng minh engine nào nhanh hơn.
  `count(p) LIMIT 1` trả một hàng tổng hợp sáu path.
- Lọc endpoint vẫn có path đi qua node tenant B; kiểm mọi node và active edge loại path đó.
  Thu hồi cạnh trung gian làm path A–B–L1 không còn được dùng.
  WHERE mẫu dùng identity/scope đã chốt, không chứng minh DB role hoặc authorization production.
- Ghi schema ID unique bằng lời chưa ngăn hai node trùng; constraint thực mới chặn.
  Cleanup chỉ node gắn run ID và constraint riêng; xác nhận DB rỗng, không còn constraint thử.
- Parser Turtle/SPARQL thật đọc blank subject và literal có language tag; thêm triple lặp
  không tăng kích thước graph. IRI khác string literal cùng chữ; subclass triple không tự
  materialize type Person khi không có reasoner.
- Chi phí dùng đơn vị giả để kiểm cộng maintenance và mẫu số cùng task thành công.
  Không có giá provider hoặc inference, không chạy LLM extraction, community-report generation,
  Leiden, RDFS/OWL reasoner hay benchmark GraphRAG thật.

[Lifecycle](practice/runtime-evidence/optional-card-review/server-lifecycle.json): kiểm đúng process
Java thuộc private test home trước khi dừng; port 17687 đã đóng. Log startup có telemetry/discovery
mặc định của vendor, không nhận đã audit mọi kết nối mạng của process. Project D1 không bị ghi.

## Render và chuỗi bằng chứng

[UI/check receipt](practice/runtime-evidence/optional-card-review/check.json):
25 thẻ × 3 mode desktop/mobile/dark = 75 lượt lật, 150 mặt và 3 lượt danh sách.
React Deck/Review thật, API writes bị intercept; không FSRS/D1/provider writes.
Khớp front/back/example, không lỗi trang/overflow ngang; ghi chú
[chat bubble](card-render-ui-notes.md) vẫn còn, không nhận mọi vị trí cuộn không che preview.

`npm run validate` và `npm run content:check` exit 0; giữ 324 ID thẻ/350 ID câu so với trước lô,
87 nguồn giảng khác giữ nguyên byte. Tổng bảy lô: 972 lượt lật, 1.944 mặt và 30 lượt danh sách.
[Manifest/audit hiện hành](practice/runtime-evidence/content-review-current-audit.json)
phát lại overlay từng deck trên question-first-pass, không sửa receipt lịch sử.

## Ý gần nhau và quyết định còn chờ

| Nhóm | Ranh giới sau review |
|---|---|
| Property graph / Node, relationship, property | Mô hình và khả năng label/type khác nhận diện thực thể/thuộc tính cạnh trong query. |
| Graph traversal / Bounded traversal | Semantics path/direction/cycle khác ngân sách/ràng buộc runtime; không coi hop cap là cost cap. |
| GraphRAG / Local search / Global search | Một implementation/pipeline khác hai đường query với context/report/budget riêng. |
| Chi phí GraphRAG / Graph maintenance cost | Phép so tổng scope/task thành công khác cập nhật, invalidation và churn của dẫn xuất. |
| Edge provenance / Metadata/Dataset provenance | Assertion cạnh/span có thể nhiều nguồn/mâu thuẫn, khác quyền sửa metadata hoặc lịch sử toàn dataset. |
| Graph schema / Entity resolution / Extraction error | Ràng buộc được thực thi, identity/linking và lỗi evidence/time/negation là ba năng lực khác. |
| Graph retrieval baseline / Baseline B1 | Kiểm semantics đa tập/path và quyền cụ thể trước so engine, dùng lại nguyên tắc baseline B1. |

Không kết luận bảng này đủ chứng minh mọi cặp semantic trong 324 thẻ khác nhau.
[Một front cần duyệt](practice/runtime-evidence/optional-card-review/pending-fronts.json):
“Khi nào graph thắng bảng” đề xuất thành “Khi nào nên thử graph thay bảng?” để bỏ tiền đề.
Back hiện tại đã trả lời có điều kiện; chưa đổi front/ID/SRS. Không áp migration cũ hay seed.

## Nguồn chính thức

- [Neo4j MATCH](https://neo4j.com/docs/cypher-manual/current/clauses/match/),
  [WHERE](https://neo4j.com/docs/cypher-manual/current/clauses/where/),
  [parameters](https://neo4j.com/docs/cypher-manual/current/syntax/parameters/).
  Thực thi Neo4j 2026.10.2; không suy mọi version/graph DB giống hệt.
- [W3C RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/):
  subject/predicate/object, IRI/blank/literal và set semantics. Không phủ mọi mở rộng RDF mới.
- [Microsoft GraphRAG indexing methods](https://microsoft.github.io/graphrag/index/methods/),
  [default dataflow](https://microsoft.github.io/graphrag/index/default_dataflow/),
  [local](https://microsoft.github.io/graphrag/query/local_search/) và
  [global search](https://microsoft.github.io/graphrag/query/global_search/).
  Đây là đối chiếu mô tả pipeline, không bằng chứng đã chạy các bước LLM/Leiden.

Đối chiếu 2026-12-04. Không sửa code app hoặc nạp D1; lô graph này chưa seed/deploy.
