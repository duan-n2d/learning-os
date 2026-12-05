---
title: 'Tùy chọn: Cypher, đường đi và property có thể kiểm'
summary: Từ graph ba người tới đếm đường đi, chọn property bằng tham số và giữ ranh giới quyền.
category: Thực hành
level: intermediate
minutes: 30
order: 75
concepts:
- ai/knowledge-graphs
- ai/graphrag
tags:
- optional
- worked-example
---

# Chuẩn bị Cypher bằng một graph kiểm tay được

Bài tùy chọn này không tính vào điều kiện qua bậc bắt buộc. Đọc node, label, relationship và property trước khi chạy query. Bạn có thể vẽ graph và tính kết quả bằng tay; nếu dùng Neo4j hoặc môi trường Cypher khác, kiểm cú pháp/version và chạy trên database bài tập riêng, không dùng dữ liệu công việc.

## Tạo ba người và hai quan hệ

```cypher
CREATE (a:Person {id:'A', name:'An'}),
       (b:Person {id:'B', name:'Bình'}),
       (c:Person {id:'C', name:'Chi'}),
       (a)-[:MANAGES {source:'org-v1', active:true}]->(b),
       (b)-[:MANAGES {source:'org-v1', active:true}]->(c);
```

Kết quả mong đợi là ba node, hai cạnh có hướng từ người quản lý tới người được quản lý. `id` là định danh nghiệp vụ trong ví dụ, `name` không được dùng làm khóa hợp nhất. Chỉ chạy CREATE này một lần trên database rỗng của bài; chạy lại có thể tạo thêm node vì đoạn mã không thiết lập uniqueness constraint hoặc MERGE. Đó là lỗi ingest cần nhận biết, không phải graph tự khử trùng.

Cú pháp mẫu đối chiếu [Cypher MATCH chính thức](https://neo4j.com/docs/cypher-manual/current/clauses/match/); cần kiểm driver/version nếu thực thi.

## 1. Đọc node

```cypher
MATCH (p:Person) RETURN p.id ORDER BY p.id;
```

Expected là A, B, C. Label Person chọn nhóm node; p là biến query, không phải tên bảng. Nếu có sáu hàng sau hai lần chạy CREATE, điều tra việc nạp lại trước khi sửa query thành DISTINCT để che lỗi nguồn.

## 2. Quan hệ trực tiếp

```cypher
MATCH (p:Person)-[:MANAGES]->(:Person {id:'C'}) RETURN p.id;
```

Expected là B. Chiều mũi tên quan trọng: đảo chiều tìm người C quản lý sẽ không có kết quả trong graph hiện tại. Đây là cơ sở để đọc query do LLM viết thay vì tin hình dạng ASCII trông hợp lý.

## 3. Quan hệ hai bước

```cypher
MATCH (p:Person)-[:MANAGES]->(:Person)-[:MANAGES]->(:Person {id:'C'})
RETURN p.id;
```

Expected là A. Query này cố định hai bước để người mới kiểm tay, chưa cần traversal không giới hạn. Khi có quan hệ chu kỳ hoặc node hub, cần giới hạn độ sâu, thời gian và số kết quả; không thử path vô hạn để xem điều gì xảy ra.

## 4. Kiểm hiệu lực và bằng chứng

```cypher
MATCH (p:Person)-[r:MANAGES]->(:Person {id:'C'})
WHERE r.active = true
RETURN p.id, r.source;
```

Expected là B, org-v1. Đổi cạnh B→C thành active=false trong bản dữ liệu thử rồi chạy lại: không còn hàng. Muốn kiểm đường hai bước còn hiệu lực phải kiểm cả hai cạnh, không chỉ cạnh cuối. Source gắn trên cạnh là nơi đối chiếu tài liệu, không là bằng chứng tự động rằng cạnh đúng.

## 5. Không có đáp án và tham số

```cypher
MATCH (p:Person)-[:MANAGES]->(:Person {id:$person_id}) RETURN p.id;
```

Trong client/driver, truyền person_id='Z' bằng cơ chế parameter của công cụ đang dùng; expected rỗng. Không ghép chuỗi người dùng vào query. Với person_id='C', expected B; quyền truy cập và read-only vẫn phải ở backend, không do parameter tự tạo.

## Hai đường đến cùng node không phải hai node

Fixture tiếp theo độc lập với ba Person ở trên, dùng label RouteDemo và quan hệ LINK. Tạo một lần trong database bài tập: S→L→T và S→R→T. Có bốn node, hai đường dài đúng hai cạnh từ S tới T. Không suy số hàng RETURN bằng số node duy nhất.

```cypher
CREATE (s:RouteDemo {id:'S'}), (l:RouteDemo {id:'L'}),
       (r:RouteDemo {id:'R'}), (t:RouteDemo {id:'T'}),
       (s)-[:LINK]->(l), (s)-[:LINK]->(r),
       (l)-[:LINK]->(t), (r)-[:LINK]->(t);
```

```cypher
MATCH (:RouteDemo {id:'S'})-[:LINK*2]->(target:RouteDemo)
RETURN target.id ORDER BY target.id;
```

Expected là hai hàng T,T: mỗi đường khớp đóng góp một hàng. Nếu mục tiêu là các endpoint duy nhất, dùng DISTINCT trên cột trả về. Nếu mục tiêu là số tuyến, tự bỏ hàng lặp sẽ làm mất thông tin.

```cypher
MATCH (:RouteDemo {id:'S'})-[:LINK*2]->(target:RouteDemo)
RETURN DISTINCT target.id ORDER BY target.id;
```

Expected là một hàng T. Tự đối chiếu đường đi để không dùng DISTINCT che node bị ingest trùng:

```cypher
MATCH path=(:RouteDemo {id:'S'})-[:LINK*2]->(:RouteDemo)
RETURN [node IN nodes(path) | node.id] AS route ORDER BY route;
```

Expected là `[S,L,T]` và `[S,R,T]`. `*2` cố định đúng hai relationship trong cú pháp ví dụ đã kiểm; không phải tìm mọi độ sâu. Xem [RETURN/DISTINCT của Cypher](https://neo4j.com/docs/cypher-manual/current/clauses/return/). DISTINCT áp cho tổ hợp các cột trả về: thêm cột route/path có thể khiến hai hàng tiếp tục khác nhau dù cùng target.

## Property tĩnh khác chọn tên property bằng parameter

Thêm một property thật tên field cho An để hai cách đọc có kết quả phân biệt được. Đây là thao tác chuẩn bị dữ liệu giả, không chạy SET bằng quyền của runner chỉ đọc cho model.

```cypher
MATCH (p:Person {id:'A'}) SET p.field='literal-property';
```

```cypher
MATCH (p:Person {id:'A'}) RETURN p.field;
```

Expected là `literal-property`. Dấu chấm đọc property tên field, không coi đó là biến parameter. Với field parameter bằng name:

```cypher
MATCH (p:Person {id:'A'}) RETURN p[$field];
```

Expected là An. Nếu truyền field bằng tên property không tồn tại, phép đọc này cho NULL trong fixture, không có nghĩa truy vấn tự cấp quyền đọc mọi field. Parameter hóa giá trị tên property không thay allowlist của sản phẩm hoặc quyền DB. Không ghép chuỗi model gửi vào query để tạo identifier.

Đoạn Python sau dùng driver chính thức, lưu thành `read_graph_field.py`. Trong môi trường thực hành riêng cài neo4j driver, đặt ba biến môi trường `NEO4J_URI`, `NEO4J_USER` và `NEO4J_PASSWORD` theo database bài tập của bạn; không lưu password trong repo hoặc log. Hàm chỉ cho đọc name theo policy nhỏ của bài, không dùng nó làm lớp phân quyền production duy nhất.

```python
import os
from neo4j import GraphDatabase

def read_field(session, requested_field):
    if requested_field not in {'name'}:
        raise ValueError('field_not_allowed')
    return session.run('''MATCH (p:Person {id:$person_id})
        RETURN p[$field] AS value''', person_id='A', field=requested_field).value('value')

def main():
    with GraphDatabase.driver(os.environ['NEO4J_URI'],
            auth=(os.environ['NEO4J_USER'], os.environ['NEO4J_PASSWORD'])) as driver:
        driver.verify_connectivity()
        with driver.session(database='neo4j') as session:
            values = read_field(session, 'name')
            assert values == ['An']
            print(values)

if __name__ == '__main__':
    main()
```

Tự thử requested_field='field' hoặc tên nhạy cảm giả: phải bị chặn trước session.run, dù graph có property đó. Đối chiếu [dynamic property access](https://neo4j.com/docs/cypher-manual/current/expressions/node-relationship-operators/). Quyền tenant, role đọc, timeout và giới hạn dữ liệu vẫn cần ở backend/DB; một allowlist tên field trong client không thay các lớp đó.

## Tự kiểm và nối GraphRAG

Lưu file graph, toàn bộ query và expected result trước khi dùng LLM. Thêm hai người cùng name nhưng khác id, xác nhận không tự gộp. Tạo report ngắn viết tay có nhãn synthetic để học đường truy vấn graph → bằng chứng → câu trả lời; chưa gọi đó là đánh giá pipeline trích xuất GraphRAG thật.

## Khi nào KHÔNG nên dùng

Không chuyển dữ liệu sang graph chỉ vì có hai quan hệ. SQL join có thể giải cùng câu hỏi; so cùng nguồn và rubric trước khi thêm hạ tầng. Đọc [quyết định graph](/library/ai-eng/graph-decision) để kiểm chi phí cập nhật, ACL và lỗi cạnh sai.
