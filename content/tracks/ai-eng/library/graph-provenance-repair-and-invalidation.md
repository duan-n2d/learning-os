---
title: '[Tùy chọn] Tách false merge, kiểm nguồn bắc cầu và tính vùng phải invalidate'
summary: Giữ provenance của từng cạnh khi tách thực thể; fail closed khi lineage chưa đủ; chỉ invalidate artifact phụ thuộc dữ liệu, không xóa audit chỉ vì có liên kết.
category: Thực hành
level: advanced
minutes: 40
concepts: [ai/knowledge-graphs, ai/graphrag, ai/responsible-ai]
tags: [optional, provenance, entity-resolution, invalidation]
---

## Chuẩn bị và ba đầu ra khác nhau

Đọc entity ID, source/version, community report và ACL trước. Bài tùy chọn này dùng graph nhỏ dưới dạng tuple Python; đây là oracle lập kế hoạch, **không phải** phép đo chất lượng entity resolution hoặc một lần cập nhật Neo4j. Phần Cypher/uniqueness thật nằm trong bài đường đi/null/retry.

G20 trả danh sách cạnh cần rewire theo provenance. G23 trả trạng thái đầy đủ nguồn và quyền xem report. G26 trả tập artifact cần invalidate theo **loại dependency**. Không hoán đổi ba kết quả này: được phép xem một report không chứng minh report còn mới; biết artifact đã stale cũng không tự cấp quyền đọc nó.

## 1. Tách hai bản ghi đồng danh mà không chuyển nhầm cạnh

Hai source record r1 và r2 đều ghi tên “An”, bị ghép nhầm vào entity M. Fixture đã có quyết định sửa do người review cung cấp: r1 thuộc E1, r2 thuộc E2. Đây là **gold mapping của bài**, không phải thuật toán suy danh tính từ tên.

Có cạnh incoming `doc1 → M` mang r1, incoming `doc2 → M` mang r2 và hai cạnh outgoing M → C1/C2 lần lượt mang r1/r2. Chỉ thay node đích của incoming sẽ bỏ sót outgoing. Phải thay endpoint M theo **provenance của từng cạnh**, giữ nguyên type/source và không chuyển cạnh r1 sang E2.

Nếu cạnh thiếu source record hoặc một cạnh tổng hợp không phân bổ được provenance, chưa đủ dữ kiện để tự rewire: đưa vào hàng chờ review. Không dùng tên hiển thị để đoán.

## 2. Nguồn bắc cầu phải đầy đủ trước khi giao quyền

Report R dùng trực tiếp nguồn A và summary B; B được tạo từ nguồn C. Người dùng chỉ có A chưa đủ quyền xem R vì C cũng ảnh hưởng nội dung. Trước khi xét phép bao hàm quyền, phải biết B là derived artifact và manifest của B đã đầy đủ.

Nếu hệ thống biết B là summary nhưng không có lineage của B, không được coi B như một nguồn gốc vô hại. Fixture trả `incomplete`; nó không tự gọi C là public. Đây là kiểm tính đầy đủ của provenance rồi mới kiểm quyền, khác một phép giao trực tiếp hai tập capability đã đầy đủ.

## 3. Invalidation theo dependency dữ liệu

Nguồn S1 cấp dữ liệu cho edge E1, report R1 và answer cache C1; audit A1 chỉ **tham chiếu** S1 để ghi việc đã xảy ra. Khi S1 bị xóa, E1/R1/C1 phải invalidate theo hợp đồng bài. Không xóa A1 chỉ vì nó có đường liên kết: retention của audit là policy khác. Cache C2 phụ thuộc nguồn S2 không bị ảnh hưởng.

Oracle trả vùng ảnh hưởng, không tự thực thi delete. Sau đó còn phải định nghĩa thao tác tương ứng: gỡ khỏi retrieval, đánh dấu stale, rebuild hoặc revoke. Không suy “invalidate = xóa sạch mọi lịch sử”.

## Ví dụ chạy được

```python
# kernel-completion-example
edges = [("doc1", "MENTIONS", "M", "r1"), ("doc2", "MENTIONS", "M", "r2"),
         ("M", "WORKS_AT", "C1", "r1"), ("M", "WORKS_AT", "C2", "r2")]
gold_identity = {"r1": "E1", "r2": "E2"}
def rewire(edge):
    a, relation, b, source_record = edge
    if source_record not in gold_identity:
        raise ValueError("provenance needs review")
    entity = gold_identity[source_record]
    return (entity if a == "M" else a, relation, entity if b == "M" else b, source_record)
repaired = [rewire(e) for e in edges]
assert repaired == [("doc1", "MENTIONS", "E1", "r1"), ("doc2", "MENTIONS", "E2", "r2"),
                    ("E1", "WORKS_AT", "C1", "r1"), ("E2", "WORKS_AT", "C2", "r2")]

base_sources = {"A", "C"}
manifests = {"R": ["A", "B"], "B": ["C"]}
def source_closure(node, manifests, visiting=None):
    visiting = set() if visiting is None else visiting
    if node in base_sources:
        return {node}
    if node in visiting or node not in manifests:
        raise ValueError("incomplete or cyclic provenance")
    leaves = set()
    for dependency in manifests[node]:
        leaves |= source_closure(dependency, manifests, visiting | {node})
    return leaves
sources = source_closure("R", manifests)
assert sources == {"A", "C"}
assert not sources <= {"A"}
try:
    source_closure("R", {"R": ["A", "B"]})
    raise AssertionError("missing B manifest must fail")
except ValueError:
    incomplete_denied = True

# (input, output, kind): only data dependencies propagate staleness here.
dependencies = [("S1", "E1", "data"), ("E1", "R1", "data"), ("R1", "C1", "data"),
                ("S1", "A1", "audit-reference"), ("S2", "C2", "data")]
affected = {"S1"}
while True:
    grown = affected | {b for a, b, kind in dependencies if kind == "data" and a in affected}
    if grown == affected:
        break
    affected = grown
invalidate = sorted(affected - {"S1"})
assert invalidate == ["C1", "E1", "R1"]
assert "A1" not in invalidate and "C2" not in invalidate
RESULTS = {"G20": repaired, "G23": {"sources": sorted(sources), "incomplete_denied": incomplete_denied},
           "G26": invalidate}
```

## Bài nộp và tiêu chí đạt

Thêm một cạnh r3 không có mapping: phải dừng để review. Thêm một summary B2 dùng nguồn A nhưng giữ B dùng C: việc thêm nhánh public không làm nhánh private biến mất. Với invalidation, thêm một dependency dữ liệu R1 → export X1 và một reference audit X1 → log L1: X1 stale, L1 không tự bị xóa.

Nộp bảng cạnh trước/sau, source manifest và vùng invalidate kèm lý do từng phần tử. Đạt khi không chuyển nhầm nguồn r1/r2, thiếu lineage bị từ chối, và vùng ảnh hưởng tối thiểu đúng contract. Dành thêm khoảng 60 phút cho các biến thể ngoài phiên 25 phút.

## Khi nào không nên dùng

Không tự tách/hợp nhất thực thể chỉ vì tên trùng hoặc khác. Không coi thiếu lineage là nguồn public. Không áp thuật toán closure trên mọi loại cạnh như nhau; quyền, provenance, audit và phụ thuộc tái tính có semantics khác nhau. Không gọi oracle tuple là engine graph hay kiểm chứng trên dữ liệu thực tế.
