---
title: '[Tùy chọn] Cypher — đường đi có hướng, IN với null và MERGE khi retry'
summary: 'Chạy ba oracle trên Neo4j riêng: tập đích theo loại/hướng cạnh, boolean ba giá trị và uniqueness của khóa nghiệp vụ qua commit/rollback.'
category: Thực hành
level: advanced
minutes: 45
concepts: [ai/knowledge-graphs, ai/graphrag, ai/evaluation]
tags: [optional, cypher, null, uniqueness]
---

## Điều kiện chạy và phạm vi tùy chọn

Đọc Cypher chuẩn bị, node/relationship và transaction trước. Đây là chương tùy chọn, không phải điều kiện qua bậc AI bắt buộc. Cần Neo4j riêng bind loopback `127.0.0.1:17688` và Python driver `neo4j`. Không tắt auth của server đang phục vụ người khác để chạy bài.

Code từ chối URI khác và từ chối database đã có node. Fixture có nhãn/run ID riêng; chỉ dọn node của lần chạy và chỉ bỏ constraint nếu chính lần chạy tạo. Hãy đọc script trước khi chạy. Cài driver vào môi trường Python riêng; không thêm framework vào ứng dụng học tập.

## 1. Oracle G8: hướng, type và giới hạn hop cùng quyết định tập đích

Document d nhắc service A. A phụ thuộc B, B phụ thuộc C, C phụ thuộc A. C có kind db. D cũng có kind db nhưng cạnh là **D → A**. Truy vấn đi từ d qua MENTIONS rồi theo DEPENDS_ON có hướng từ một đến hai hop chỉ tìm C. D không được nhận vì nó nằm ở hướng ngược; chu trình C → A không cho phép đi vô hạn.

Expected là tập ID, không phải số hàng. `DISTINCT` dùng để biểu diễn tập đích nếu có nhiều đường; điều đang kiểm là điều kiện đường đi, không chỉ đếm row sau join. Nếu bạn đổi loại cạnh hoặc bỏ mũi tên, đó là một truy vấn khác và phải dựng lại oracle.

## 2. Oracle G16: unknown không phải false

Với parameter `codes=["A", null]`, A IN codes là true, B IN codes là null và null IN codes cũng là null. WHERE chỉ giữ hàng có predicate true, nên chỉ A còn lại. `NOT` của null vẫn là null, không biến B thành hàng được giữ.

Với danh sách rỗng, `null IN []` là false. Đừng ép null thành chuỗi rỗng để “đơn giản hóa” vì sẽ đổi nghĩa của missing/unknown. Đối chiếu [working with null](https://neo4j.com/docs/cypher-manual/current/values-and-types/working-with-null/); expected dưới đây cũng được kiểm trên engine thật của lab.

## 3. Oracle G25: natural key và transaction outcome

Khóa nghiệp vụ của event là cặp `(run, external_id)` trong fixture. Property uniqueness constraint buộc cặp đó duy nhất trên node KernelEvent có đủ hai property. Đây không phải node-key/existence constraint: chương trình vẫn phải yêu cầu trường khóa trước khi gửi ingest.

Hai transaction MERGE cùng khóa cho một node. CREATE cùng khóa bị constraint từ chối. Transaction tạo event khác rồi rollback không để lại node. Những quan sát này không chứng minh email/webhook ngoài transaction được thực thi đúng một lần. Xem [property uniqueness constraints](https://neo4j.com/docs/cypher-manual/current/schema/constraints/create-constraints/).

## Ví dụ chạy được trên database riêng

```python
# kernel-completion-example
import os
import uuid
from neo4j import GraphDatabase
from neo4j.exceptions import ClientError

uri = os.environ.get("NEO4J_URI", "bolt://127.0.0.1:17688")
assert uri == "bolt://127.0.0.1:17688", "Use the isolated local lab only"
run = str(uuid.uuid4())
constraint = "kernel_completion_identity"
with GraphDatabase.driver(uri, auth=None) as driver:
    driver.verify_connectivity()
    with driver.session(database="neo4j") as session:
        assert session.run("MATCH (n) RETURN count(n) AS n").single()["n"] == 0
        existed = bool(list(session.run("SHOW CONSTRAINTS YIELD name WHERE name=$name RETURN name", name=constraint)))
        try:
            session.run("""CREATE
              (d:KernelCompletion {run:$run,id:'d',kind:'document'}),
              (a:KernelCompletion {run:$run,id:'A',kind:'service'}),
              (b:KernelCompletion {run:$run,id:'B',kind:'service'}),
              (c:KernelCompletion {run:$run,id:'C',kind:'db'}),
              (x:KernelCompletion {run:$run,id:'D',kind:'db'}),
              (d)-[:MENTIONS]->(a),(a)-[:DEPENDS_ON]->(b),
              (b)-[:DEPENDS_ON]->(c),(c)-[:DEPENDS_ON]->(a),(x)-[:DEPENDS_ON]->(a)""", run=run).consume()
            reached = session.run("""MATCH (d:KernelCompletion {run:$run,id:'d'})-[:MENTIONS]->(s)
              -[:DEPENDS_ON*1..2]->(target) WHERE target.kind='db'
              RETURN collect(DISTINCT target.id) AS ids""", run=run).single()["ids"]
            assert sorted(reached) == ["C"]
            predicates = session.run("UNWIND ['A','B',null] AS code RETURN code IN $codes AS p", codes=["A", None]).value()
            assert predicates == [True, None, None]
            kept = session.run("UNWIND ['A','B',null] AS code WITH code WHERE code IN $codes RETURN code", codes=["A", None]).value()
            assert kept == ["A"]
            assert session.run("RETURN null IN [] AS p").single()["p"] is False

            session.run("CREATE CONSTRAINT kernel_completion_identity IF NOT EXISTS FOR (e:KernelEvent) REQUIRE (e.run,e.external_id) IS UNIQUE").consume()
            for _ in range(2):
                session.run("MERGE (e:KernelCompletion:KernelEvent {run:$run,external_id:'event-1'}) SET e.value=1", run=run).consume()
            conflict = False
            try:
                session.run("CREATE (:KernelCompletion:KernelEvent {run:$run,external_id:'event-1'})", run=run).consume()
            except ClientError as error:
                assert "Constraint" in error.code
                conflict = True
            assert conflict
            tx = session.begin_transaction()
            tx.run("CREATE (:KernelCompletion:KernelEvent {run:$run,external_id:'rolled-back'})", run=run).consume()
            tx.rollback()
            cardinality = session.run("MATCH (e:KernelEvent {run:$run}) RETURN count(e) AS n", run=run).single()["n"]
            assert cardinality == 1
        finally:
            session.run("MATCH (n:KernelCompletion {run:$run}) DETACH DELETE n", run=run).consume()
            if not existed:
                session.run("DROP CONSTRAINT kernel_completion_identity IF EXISTS").consume()
RESULTS = {"G8": sorted(reached), "G16": {"predicates": predicates, "kept": kept},
           "G25": {"nodes": cardinality, "duplicate_rejected": conflict}}
```

## Tự kiểm và nếu kẹt

Nếu driver không kết nối, kiểm process/port và cấu hình database riêng; không sửa URI thành database công việc. Nếu CREATE duplicate không báo lỗi, xem constraint có đúng label và đủ property không. Nếu WHERE cho B đi qua, kiểm có dùng `coalesce` hoặc bỏ parameter null ngoài ý muốn không.

Nộp tập đích C, ba boolean, danh sách A, số node một và bằng chứng duplicate/rollback. Thử một nhánh khác cùng tới C: tập ID vẫn có một C dù có nhiều đường. Dành thêm 60–90 phút cho cài runtime và biến thể; không tính đó là 25 phút đọc hướng dẫn.

## Khi nào không nên dùng

Không cần graph cho một phép lookup bảng đơn giản đã đủ. Không dùng `MERGE` như thay thế mọi transaction/idempotency contract. Không bỏ run filter hoặc chạy cleanup mẫu trên database chứa dữ liệu khác. Không tính bài tùy chọn này vào điều kiện qua các mốc bắt buộc.
