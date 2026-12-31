# Bảy đề thay LLMOps và Graph cuối của nhóm29 cặp

[Bản nháp đầy đủ](question-replacement-drafts-04.json) có4 câu LLMOps và3 câu Graph tùy chọn. Đủ29 cặp đã được ghi từ trước đều có đề thay cụ thể, chưa áp dụng vào YAML/ID và chưa được duyệt. Đây không phải nghiệm thu trùng ý của toàn350 câu; phần audit xuyên bank vẫn mở.

| Vị trí | ID cũ | ID mới dự kiến | Kỹ năng mới |
|---|---|---|---|
| llmops Q7 | `s_473297552c2fbc09` | `s_3fefa1c1360ad7e2` | Tính latency task/critical path khi hai tool song song. |
| llmops Q20 | `s_2b4f7c25e03835c5` | `s_f945a574333f0d9b` | Tính số lượt hòa vốn cache, gồm lượt ghi đầu. |
| llmops Q18 | `s_bb3707e2869b4703` | `s_3e0ae64a0a49e287` | Nhận biết sample trace chọn theo outcome không cho mẫu số toàn hệ. |
| llmops Q40 | `s_d658f85e83beaf8f` | `s_ac6a3820da04648c` | Tính paired win/loss/tie score, không đồng nhất với accuracy/significance. |
| graph Q14 | `s_88c004500edcbb09` | `s_72d71805898ab358` | Đếm hai path tới một node và phân biệt RETURN với DISTINCT. |
| graph Q24 | `s_c97664e38de7b0c7` | `s_b22c680585710dcc` | Đọc property tĩnh p.field so với lookup p[$field]. |
| graph Q27 | `s_31ea91a979607cf7` | `s_865b8cc3775883c3` | Giữ scope blank-node label khi parse/hợp hai tài liệu RDF. |

Type/difficulty giữ theo vị trí cũ để không tự đổi blueprint; chưa hiệu chỉnh độ khó trên người học. Graph vẫn thuộc phần tùy chọn, không tự thành điều kiện bắt buộc qua bậc.

## Review câu gần và điều chỉnh hướng nháp

Đã đọc lại đầy đủ graph Q3/Q4/Q9/Q12/Q16/Q20/Q21/Q25 và llmops Q3/Q6/Q8/Q19/Q22/Q25/Q30/Q35/Q43/Q48 để đối chiếu:

- Latency overlap yêu cầu đọc quan hệ phụ thuộc và tính150ms thay vì cộng210ms, khác định nghĩa p95 hoặc yêu cầu giữ workload tương đương.
- Cache hỏi phép tính hòa vốn với giá giả định, khác llmops Q6 chọn prompt caching. Lượt ghi đã phục vụ request đầu nên không cộng thêm một lượt ngoàiN.
- Sampling theo outcome có thể cho cùng sáu trace success từ hai quần thể khác nhau. llmops Q22 hỏi độ phủ span trong20 task đã biết; đủ span trong sample không sửa việc chọn sample theo thành công.
- Pairwise score có quy ước tie rõ và phép tính7/12; khác llmops Q3/Q23 về position/verbosity bias của judge. Cả hai cùng sai vẫn có thể tie nên metric này không thay accuracy.
- graph Q4 hỏi hướng/phạm vi đường1..3 và có giải thích khả năng lặp; đề mới cho graph cụ thể để tính số path và số distinct endpoint. Biết tên DISTINCT chưa đủ nếu đếm nhầm cạnh hoặc chỉ tìm cạnh trực tiếp.
- Hướng OPTIONALMATCH/WHERE ban đầu quá gần đề SQL Q36 mới về predicate/null-extension, nên đã đổi graph Q24 sang static/dynamic property access. Nó khác graph Q16 về truyền một giá trị tên người: parameter không là macro thay token property sau dấu chấm.
- Blank-node label scope là quy tắc identity của cú pháp RDF giữa hai tài liệu, khác graph Q20 về false merge hồ sơ cùng tên và Q25 về lifecycle ingest/ID ổn định.

Các phân biệt này không thay audit toàn bank. Nếu phát hiện câu khác đã kiểm chính thao tác mới, đề nháp vẫn phải đổi trước áp dụng.

## Runtime đã chạy

[Receipt](practice/runtime-evidence/question-semantic-review/replacement-drafts-04.json) giữ7 oracle câu hỏi trong6 nhóm runtime:

- **OpenTelemetry SDK1.45.3 thật:** xuất1 root và4 child span trong bộ nhớ, kiểm cùng trace/parent. Timestamp giả lập cho root150ms và tổng child210ms vì overlap; không đo tốc độ app/provider hoặc collector production.
- **Số học chính xác:** cache hòa vốn tạiN=3, rẻ hơn hẳn từN=4. Paired outcomes có2wins/1loss/3ties, nửa điểm tie cho score7/12; absolute accuracy củaB trong fixture là2/3, khác score pairwise. Không chạy kiểm định ý nghĩa thống kê.
- **Sampling reference:** cùng sáu exported success xuất hiện trong hai outcome ledger6success/0failed và6success/94failed. Tỷ lệ thật có thể1 hoặc3/50; chỉ nhìn sample không xác định được mẫu số. Chưa cấu hình sampler/collector thật cho phép thử này.
- **Neo4j Community2026.10.2 thật:** query đúng hai cạnh trảD,D; DISTINCT trảD; kiểm thêm hai path A→B→D vàA→C→D. Property query tĩnh trảlegacy, dynamic với field=name trảLan, khóa thiếu trảnull. Truy vấn được đối chiếu trực tiếp với literal trong stem. DB kiểm riêng rỗng trước chạy; chỉ xóa node mang run tag của lần này, sau cleanup còn0 node và0 constraint.
- **RDFLib7.6.0/SPARQL thật:** parse hai tài liệu cùng nhãn_:b0 thành hai subject tách scope; hợp graph có2subject/2triple. Ép thủ công mọi blank node thành mộtBNode làm còn1subject; hai nguồn dùng cùng IRI có1subject nhưng không chứng minh identity ngoài đời. Không chạy reasoner hoặc extraction LLM.

`python content/tracks/ai-eng/practice/check_question_replacement_batch04.py --check` đã chạy đạt khi Neo4j riêng còn mở. Sau đó xác minh command line đúng private JVM, dừng đúng tiến trình và kiểm port17687 đóng; xem [biên bản dừng runtime](practice/runtime-evidence/question-semantic-review/draft04-runtime-stop.json). Không cài Windows service hoặc dừng Vite dùng chung. Startup Neo4j có telemetry/discovery mặc định đã ghi ở lượt kiểm trước; không tuyên bố mọi network activity của JVM đã được audit.

Nguồn ngữ nghĩa: [Cypher property operators](https://neo4j.com/docs/cypher-manual/current/expressions/node-relationship-operators/), [RDF1.1 blank-node scope](https://www.w3.org/TR/rdf11-concepts/#section-blank-nodes), [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/) và [sampling](https://opentelemetry.io/docs/concepts/sampling/). Giá, nhãn, timestamps và corpus trong các phép tính là dữ liệu giả tự đặt.

## Việc còn lại

Prerequisite cần bổ sung/làm rõ trước checkpoint nằm trong từng draft: critical path/join, cacheN, sampling theo outcome, paired ties, bag/distinct, dynamic property và blank-node scope. Chưa thêm các bài chuẩn bị này, chưa UI/worker-grade câu chưa áp dụng và chưa coi oracle đúng là độ khó đã hiệu chỉnh. [Catalog29 đề](question-replacement-catalog.md) tổng hợp phạm vi cùng các điều kiện còn thiếu.
