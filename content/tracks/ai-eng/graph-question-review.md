# Review 30 câu Graph/Cypher tùy chọn

Đã đọc đủ30 câu, sửa30 lời giải và trộn lựa chọn; giữ stem/ID/type/difficulty,
thứ tự và nghĩa đáp án đúng.29 câu single có vị trí đúng8/7/7/7, một câu multi giữ hai ý đúng.
Graph/Cypher vẫn là phần tùy chọn, không thêm vào điều kiện qua bậc bắt buộc.
Đã hoàn tất vòng review câu chữ/đáp án đầu tiên350/350 câu; còn xử lý trùng ý,
đề xuất stem và thẻ đang chờ quyết định. Chưa nghiệm thu toàn track.

## Các sửa chính

- Q4: query `KNOWS*1..3` có hướng,1–3 cạnh, có thể trả nhiều hàng cùng người.
  `RETURN a` không là tập DISTINCT; cycle hợp lệ có thể trả chính Lan.
  Tên Lan cũng chưa là ID duy nhất. Lời giải cũ chưa nói các điều kiện này.
- Q1/Q5/Q18/Q28: quan hệ không bắt buộc graph store, so SQL/recursive CTE hoặc vector baseline
  theo workload; không lấy số dòng, số node hay tên công nghệ làm capacity/SLA guarantee.
- Q3/Q9: RDF/IRI/ontology chuẩn hỗ trợ interoperability, nhưng property graph cũng dùng được
  cho nhiều ứng dụng/tổ chức. Q9 giới hạn rõ RDF1.1 triple thuần, không tổng quát sang mọi revision RDF.
- Q6/Q10: ghi rõ default workflow/global search của Microsoft GraphRAG theo tài liệu đã đối chiếu.
  Hierarchical Leiden và map/reduce community report không là yêu cầu của mọi hệ RAG dựa graph,
  cũng không bảo đảm community/summary đúng nghiệp vụ.
- Q11/Q14/Q20/Q25: phân biệt false split với false merge, ID/ngữ cảnh/provenance và lifecycle
  dẫn xuất; tên gần giống không đủ để gộp, CREATE không tự idempotent.
- Q15/Q21/Q23–26/Q30: bằng chứng từng cạnh, thời gian hiệu lực, ACL của summary/citation/cache;
  node public không làm report đã trộn private thành public. Không khôi phục nguồn đã xóa để làm link xanh.
- Q16/Q17/Q27: value parameter không thay quyền hoặc cho phép thay cú pháp tùy ý;
  LIMIT kết quả không luôn hạn chế toàn bộ work traversal.

## Từng câu

| Câu | Nhận xét | Trường thay đổi |
|---|---|---|
| Q1 | Traversal phù hợp so các lựa chọn nhưng quan hệ vẫn có thể giải bằng SQL; không khẳng định performance chưa đo. | options, answer, explanation |
| Q2 | since là property của quan hệ theo mô hình đơn giản; cần nhiều giai đoạn thì mô hình vòng đời riêng. | options, answer, explanation |
| Q3 | RDF/IRI/ontology chuẩn phù hợp interoperability; property graph không chỉ dành một ứng dụng. | options, answer, explanation |
| Q4 | Kiểm Cypher thật chiều,1..3, kết quả lặp và cycle có thể trả chính Lan; không mặc định DISTINCT. | options, answer, explanation |
| Q5 | Column warehouse là baseline aggregate phù hợp, không capacity/SLA guarantee từ500 triệu dòng. | options, answer, explanation |
| Q6 | Global search community report của MicrosoftGraphRAG là ứng viên theo docs, cần so baseline và coverage/ACL. | options, answer, explanation |
| Q7 | Phí theo từng stage, usage/retry/rate và cùng corpus; không suy report luôn là bottleneck. | options, explanation |
| Q8 | Graph có thể hữu ích ở multihop/global, không tự luôn rẻ/tốt hơn vector/SQL hoặc cầngraphmọitrườnghợp. | options, answer, explanation |
| Q9 | Giới hạn rõ RDF1.1 triple không statement property trực tiếp, không tổng quát mọi revision RDF. | options, explanation |
| Q10 | HierarchicalLeiden theo default MicrosoftGraphRAG đã đối chiếu, không mọi hệ RAG dựa graph. | options, explanation |
| Q11 | Entityresolution dựa ID/evidence, không gộp chỉ vì tên gần giống; bảo toàn provenance. | options, answer, explanation |
| Q12 | Ngoặc vuông relationship, tròn node và map ngoặc nhọn; không nghĩa mọi value đều nhét vào pattern được. | options, answer, explanation |
| Q13 | Pattern/type/direction theo câu hỏi; quyền và cap độc lập, không xóa dữ liệu để chữa query. | options, answer, explanation |
| Q14 | Gần Q11 cùng false split entityresolution; ghi ứng viên thay, không tự đổi stem. | options, answer, explanation |
| Q15 | Provenance phải hỗ trợ đúng cạnh, version/hiệu lực/quyền, không thêm citation cùng chủ đề cho có. | options, answer, explanation |
| Q16 | Driverparameter tách value, không tùy ý parameter hóa cú pháp label/type; vẫn cần policy. | options, answer, explanation |
| Q17 | Trần depth/time/results/bytes; LIMIT không bảo đảm giảm toàn work mở rộng traversal. | options, answer, explanation |
| Q18 | Giữ vector baseline trong phạm vi10ca, không suy khôngbao giờcầngraph hoặc quality100%general. | options, answer, explanation |
| Q19 | Evalslice và quan hệ có thời gian; không che regression single-source bằng điểm tổng. | options, answer, explanation |
| Q20 | False merge khác false split; tách đúng ID/ngữ cảnh và tái tạo các dẫn xuất bị ảnh hưởng. | options, answer, explanation |
| Q21 | Hiệu lực theo thời gian và sourceversion, xử lý overlap; confidence không thay timestamp. | options, answer, explanation |
| Q22 | So thông tin khả dụng/rubric công bằng, không cấm mỗi hệ xây representation riêng từtrain sources. | options, answer, explanation |
| Q23 | ACL dẫn xuất summary và citation/cache; publicnode không hợp thức hóa nội dung private đã trộn. | options, explanation |
| Q24 | Bằng chứng từng bước và logic kết luận; gần Q15, ghi ứng viên thaychờ quyết định. | options, answer, explanation |
| Q25 | ID ổn định theo hợp đồng, tombstone/lineage và version/reconciliation; CREATE không tự idempotent. | options, answer, explanation |
| Q26 | Citation nối đúng sourceversion, quyền/xóa hiện hành; không phục hồi dữ liệu xóa chỉ để mở link. | options, answer, explanation |
| Q27 | Hub/depth tạo nhiều paths; giữ pathcầnthiết đo recall/latency, gần Q17trầntraversal. | options, answer, explanation |
| Q28 | SQLjoin/recursiveCTE là baseline quan hệ sẵn có; không quan hệ nào cũng cần graphstore. | options, answer, explanation |
| Q29 | 9/10 chỉ là tập nhỏ, nguồn mới cần kiểmextraction và slice, không inference mọi corpus. | options, answer, explanation |
| Q30 | Noanswer/faithfulness ở summary và response; summary cũng có thể bịa hoặc bỏ evidence. | options, explanation |

## Neo4j và baseline đã chạy

[Native references](practice/runtime-evidence/graph-question-review/native-references.json)
ghi18 kiểm trên Neo4j Community2026.10.2 thật, Bolt127.0.0.1:17687,
và15 kiểm chạy lại nguyên query trong [bài Cypher](library/cypher-worked-example.md).
Instance dùng data/config riêng trong thư mục tạm, auth tắt chỉ cho fixture tổng hợp;
script từ chối DB có dữ liệu sẵn và chỉ cleanup node mang run ID của lần kiểm.

1. Query lấy nguyên từ stem Q4. Hai đường A→B→Lan và A→D→Lan tạo A hai lần;
   cycle Lan→A→B/D→Lan tạo Lan hai lần. Kết quả bag là A,A,B,D,L,L;
   DISTINCT mới cho A,B,D,L. Type OTHER bị loại và đảo hướng cho kết quả khác.
2. Cùng năm cạnh KNOWS được nạp SQLite memory; recursive CTE giới hạn3 bước và không dùng lại
   cùng cạnh cho kết quả bag khớp Neo4j. Không dùng phép so tiny fixture này để kết luận engine nhanh hơn.
3. Tắt hiệu lực cạnh B→Lan: raw pattern vẫn trả nó, còn query kiểm **mọi cạnh** loại đúng đường cũ.
   Khôi phục active thì kết quả trở lại. Confidence/graph membership không thay hiệu lực nguồn.
4. Parameter chứa dấu nháy và chuỗi giống Cypher độc không thành cú pháp; node count giữ nguyên.
   Không suy việc bind value đã kiểm mọi procedure/role/tenant.
5. Path A→private-tenant-B→Lan vượt scope dù hai endpoint đều tenant A.
   Kiểm mọi node theo tenant tin cậy loại đường đó; đây là query tham khảo, không test role DB.
6. Hai node tên Lan có ID khác; property since2021 đọc từ relationship WORKS_AT đúng.
   Cleanup cuối trả node count0. Receipt15 ca bài giảng ở
   [lesson-cypher-real](practice/runtime-evidence/graph-question-review/lesson-cypher-real.json).

Chưa chạy GraphRAG LLM extraction/report, Leiden, SPARQL engine, ANN hoặc benchmark production.
Neo4j có hành vi telemetry/discovery mặc định khi startup; không tuyên bố đã audit mọi network
của JVM. Sau kiểm đã dừng đúng JVM riêng và xác minh port17687 đóng, không dừng Vite dùng chung.

## Trùng ý và ID

Ba ứng viên: Q11/Q14 entity false split, Q15/Q24 thiếu evidence cạnh,
Q17/Q27 bound/filter traversal. Giữ câu đầu và đề xuất thay câu sau khi chọn năng lực mới;
[bảng ID/lý do](practice/runtime-evidence/graph-question-review/semantic-candidates.json).
Lũy kế29 nhóm ứng viên đã ghi, chưa phải kết luận không còn trùng ý toàn bộ350 câu.
Không áp dụng stem mới hoặc xóa câu. Các pending stem LLM/agents/LLMOps và23 thẻ AI vẫn để riêng.

## Kiểm worker/render

[Worker grading](practice/runtime-evidence/graph-question-review/worker-grading.json):219 ca,
thân hàm grade/normalize thực, không provider/D1.
[UI/checks](practice/runtime-evidence/graph-question-review/check.json):90 lượt desktop/mobile/dark,
khớp nội dung/feedback, không lỗi JS hoặc tràn trang; validate/content:check exit0.
So350 ID không đổi,87 nguồn giảng khác giữ hash. Tổng các receipt từng lô là2.514 ca worker
và1.050 lượt UI; không phải một lần chạy350 câu cùng lúc.
Không seed/deploy lô này; bản phát hành34 câu `ba65249` là phạm vi riêng.

## Nguồn sơ cấp

- [Cypher variable-length paths](https://neo4j.com/docs/cypher-manual/current/patterns/variable-length-paths/):
  đối chiếu với engine thực và ghi rõ pattern đang kiểm, không đổi sang cú pháp phiên bản khác.
- [W3C RDF1.1 concepts](https://www.w3.org/TR/rdf11-concepts/): triple/IRI trong phạm vi Q3/Q9;
  không gọi RDF1.1 là revision mới nhất hoặc bao quát RDF-star.
- [Microsoft GraphRAG dataflow](https://microsoft.github.io/graphrag/index/default_dataflow/),
  [global search](https://microsoft.github.io/graphrag/query/global_search/):
  hierarchical communities/reports và map/reduce theo cấu hình; không chép default chunk-size/model
  thành quy tắc bền vững hoặc coi tài liệu thay cho thực thi LLM.

Đã đọc web các trang trên; không từ readability suy native HTTP200.
