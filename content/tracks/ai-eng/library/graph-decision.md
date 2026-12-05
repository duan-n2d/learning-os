---
title: '[Tùy chọn] Khi nào cần graph và Cypher'
summary: So graph với baseline và kiểm scope định danh RDF trước khi hợp nhất nguồn; chương hoàn toàn tùy chọn.
category: Chiến lược
level: advanced
minutes: 25
order: 70
concepts:
- ai/knowledge-graphs
- ai/graphrag
tags:
- optional
---

# [Tùy chọn] Khi nào cần graph và Cypher

Đây là chapter tùy chọn sau B3, không tính vào bất kỳ điều kiện qua bậc bắt buộc nào. Dùng để so cách biểu diễn quan hệ với retrieval vector đã có. Graph có thể hữu ích khi câu hỏi cần nhiều bước quan hệ, nhưng tạo graph thêm chi phí trích xuất, hợp nhất thực thể, kiểm cạnh và cập nhật. Quan hệ rõ trong bảng có thể được SQL join giải quyết trước khi cần một graph store riêng.

Phân biệt biểu diễn RDF với property graph ở [RDF Concepts của W3C](https://www.w3.org/TR/rdf11-concepts/); graph trong lab là mô hình Neo4j.

## Chuẩn bị Cypher
Học node, relationship, property rồi đọc mẫu MATCH, WHERE, RETURN. Viết năm truy vấn nhỏ trên dữ liệu tự tạo, có ID ổn định và nguồn cho từng quan hệ. Giá trị người dùng truyền bằng parameter của driver; quyền thực thi vẫn do backend kiểm. Không coi câu Cypher hợp cú pháp là đáp án nghiệp vụ đúng. Giữ phạm vi dữ liệu nhỏ để kiểm tay được kết quả trước khi nối LLM.

## Ví dụ quan hệ có nguồn
Tạo ba người A, B, C và hai cạnh A quản lý B, B quản lý C, mỗi cạnh có nguồn và thời gian hiệu lực. Câu ai quản lý gián tiếp C cần hai bước. “Verify every relationship in the path.” (Kiểm từng quan hệ trên đường đi.) quan trọng vì chỉ một cạnh bịa có thể làm kết luận cả chuỗi sai. Hai người cùng tên không được gộp chỉ dựa chuỗi tên.

## Lỗi graph cũng là lỗi dữ liệu
Entity resolution sai hợp nhất người khác nhau; extraction thiếu cạnh làm đứt đường đi; cạnh cũ không có hiệu lực thời gian làm trả lời theo tổ chức đã đổi. Community summary còn có thể trộn nguồn private với public. Áp quyền cho dữ liệu dẫn xuất và trích dẫn, không chỉ node gốc. Theo dõi version khi chạy extraction lại để không để cạnh cũ còn sót hoặc tạo node trùng.

## RDF blank node: cùng nhãn ở hai file chưa phải cùng thực thể

RDF dùng bộ ba subject–predicate–object; đây là mô hình khác property graph của lab Neo4j. Trong cú pháp Turtle, nhãn như `_:item` là nhãn blank node trong phạm vi tài liệu, không phải business ID bền để gộp mọi nguồn. Hai file riêng cùng dùng nhãn đó không tự khẳng định cùng người. Trong cùng một tài liệu Turtle, lặp cùng nhãn lại tham chiếu cùng blank node của tài liệu đó.

Vì vậy không nối thô hai chuỗi Turtle rồi parse như một file nếu muốn giữ scope hai nguồn: nhãn trùng có thể bị nhập thành một node. Parse nguồn riêng và giữ/đổi scope blank node phù hợp trước merge (thường gọi standardize apart). Không lấy tên hiển thị hoặc chuỗi nhãn blank node làm khóa định danh nguồn chung.

Đoạn độc lập dưới dùng RDFLib; cài trong môi trường bài tập riêng, ghi version thực tế. Ví dụ được kiểm trên RDFLib7.6.0. Không gửi request mạng: Turtle nằm trong chuỗi và SPARQL chạy local. Đây không phải query Cypher hoặc một reasoner suy luận ontology.

```python
from rdflib import Graph, BNode

prefix = '@prefix ex: <urn:demo:> .\n'
left_body = '_:item ex:name "Alpha" .\n'
right_body = '_:item ex:name "Beta" .\n'
left = Graph().parse(data=prefix+left_body, format='turtle')
right = Graph().parse(data=prefix+right_body, format='turtle')
left_nodes, right_nodes = set(left.subjects()), set(right.subjects())
assert all(isinstance(node, BNode) for node in left_nodes | right_nodes)
assert left_nodes.isdisjoint(right_nodes)
merged = left + right
assert len(merged) == 2 and len(set(merged.subjects())) == 2
names = sorted(str(row.name) for row in merged.query(
    'SELECT ?name WHERE { ?subject <urn:demo:name> ?name }'))
assert names == ['Alpha', 'Beta']

# Doi hai tai lieu thanh MOT tai lieu lam nhan _:item co cung scope.
concatenated = Graph().parse(data=prefix+left_body+right_body, format='turtle')
assert len(concatenated) == 2
assert len(set(concatenated.subjects())) == 1
print(len(set(merged.subjects())), len(set(concatenated.subjects())))  # 2 1
```

Hai graph đều có hai triple, nhưng số subject khác nhau; chỉ đếm triple chưa phát hiện được lỗi nhập scope. RDFLib đã tạo blank node tách biệt cho hai lần parse độc lập trong ví dụ; không suy mọi phép cộng graph hoặc store bất kỳ đều tự sửa các BNode ID bạn đã ép trùng bằng code. Không kiểm correctness bằng chuỗi nhãn BNode cụ thể, vì parser có thể tạo ID nội bộ khác qua mỗi lần chạy.

Nếu hai nguồn cùng dùng IRI rõ như `<urn:demo:person:7>`, merge theo RDF term có thể gắn cả hai tên vào cùng subject. Điều đó chưa chứng minh hai bản ghi nghiệp vụ thật là cùng người hoặc dữ kiện không mâu thuẫn. Cần namespace/authority và entity resolution có bằng chứng. Không tự Skolemize hai nguồn thành cùng IRI chỉ vì chúng dùng cùng nhãn `_:item`.

Tự kiểm: đổi nhãn trong file phải, rồi giữ hai file tách riêng; kết quả không nên phụ thuộc nhãn tình cờ giống/khác. So thêm ca IRI chung và ca cố ý ép mọi subject thành `BNode('same')` để thấy lỗi scope. Đối chiếu [Turtle blank nodes](https://www.w3.org/TR/turtle/#BNodes) và [RDF Concepts](https://www.w3.org/TR/rdf11-concepts/#section-blank-nodes). Canonicalization để so/serialize graph và quyết định hai entity nghiệp vụ là một là những việc khác nhau.

## So với baseline
Chọn cùng mười câu gồm tra cứu một nguồn và câu quan hệ nhiều bước. Cho hai hệ cùng nguồn, cùng rubric và cùng thông tin đầu vào. Báo đúng/sai từng nhóm, chi phí ingest, latency và công bảo trì. Nếu vector đã đúng cả mười câu đơn giản, không có bằng chứng graph cần thiết cho phạm vi đó. Đừng cho graph thêm tên cạnh chứa đáp án rồi coi điểm cao hơn là so công bằng.

## Bài thực hành
Viết năm truy vấn Cypher, trong đó có điều kiện không tìm thấy, node cùng tên và quan hệ hết hiệu lực. Giới hạn độ sâu traversal, timeout và số kết quả, nhất là node hub có nhiều cạnh. Thêm một cạnh sai có chủ đích và kiểm câu trả lời có phát hiện thiếu nguồn không. Lưu sơ đồ, truy vấn, expected result và bảng so với vector/SQL. Không cần xây hệ multi-agent để làm bài này.

## Bắt đầu trước khi đọc GraphRAG
Làm [năm query Cypher](/library/ai-eng/cypher-worked-example) trên ba người A–B–C. Có dữ liệu CREATE, MATCH, WHERE, parameter và expected result. Vẽ và tính tay trước nếu chưa cài graph engine. Report GraphRAG viết tay chỉ là synthetic để hiểu cấu trúc, không đo được entity extraction bằng LLM. Chỉ sau khi truy vấn quan hệ được kiểm đúng mới so graph/vector trên cùng nguồn và rubric.

## Khi nào KHÔNG nên dùng
Không dùng GraphRAG chỉ vì nó nằm ở cuối danh sách công nghệ. Không có nguồn kiểm cạnh hoặc không có năng lực cập nhật graph là dấu hiệu nên giữ baseline đơn giản. Graph không phải cơ chế tự xác minh sự thật. Quay lại [RAG có vòng đời](/library/ai-eng/ingestion-acl-freshness) nếu vấn đề chính là ingest hoặc quyền, không phải biểu diễn quan hệ.
