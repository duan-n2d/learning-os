---
title: '[Tùy chọn] Đối soát phí graph, chọn route theo workload và chấm cạnh có thời gian'
summary: Không cộng roll-up span với invoice attempt; không lấy trung bình p95 của nhiều workload; tính exact-match edge precision/recall theo hướng và khoảng thời gian đã chốt.
category: Thực hành
level: advanced
minutes: 40
concepts: [ai/graphrag, ai/evaluation, ai/llm-observability]
tags: [optional, cost, workload, temporal-edges]
---

## Chuẩn bị

Đọc baseline graph/vector, chi phí và eval trước. Mọi giá, latency, quality và freshness ở đây là **số liệu giả của bài**, không phải benchmark nhà cung cấp hoặc giá model hiện hành. Chạy Python stdlib để kiểm phép tính; bài không gọi model hay dịch vụ trả phí.

G7 đối soát billable attempts; G18 tìm route khả thi dưới constraint của từng workload; G29 chấm tuple quan hệ theo exact-match. Tách ba mẫu số để một dashboard tổng hợp không che mất lỗi.

## 1. Span tree không phải hóa đơn

Một parent span báo roll-up 10 đơn vị, hai child span tương ứng attempts a1/a2 có invoice 4 và 6. Cộng cả ba ra 20 là đếm hai lần. Attempt a3 đã dispatch nhưng chưa có usage: phần biết chắc là 10, còn một attempt chưa định giá, không phải tổng phí đã chốt bằng 10.

Ledger dedup theo billable attempt ID. Nếu cùng ID xuất hiện hai giá khác nhau, bài yêu cầu conflict thay vì tùy chọn bản lớn/nhỏ. Một provider request có thể sinh retry attempt mới; một trace span cũng có thể chỉ bao bọc thao tác không tính phí. Vì vậy không dùng số span làm số billable invocation.

## 2. Route phải thỏa SLA riêng của từng workload

W1 là câu hỏi ngữ nghĩa; W2 là reachability. Mỗi workload yêu cầu p95 ≤600 ms, cost ≤10 đơn vị, freshness ≤30 giây và quality ≥0,9 trên gold của chính workload đó. Vector tốt ở W1 nhưng quality W2 chỉ 0,7. Graph tốt ở W2 nhưng p95 W1 là 800 ms. Một route phù hợp trong fixture là vector cho W1, graph-fresh cho W2.

Không lấy `(p95_W1 + p95_W2)/2` làm p95 tổng; muốn p95 tổng cần phân phối request/latency phù hợp. Một biến thể graph-stale có latency tốt nhưng freshness 40 giây vẫn bị loại. Bài chỉ kiểm **tính khả thi theo bảng**, chưa đo overhead router, hạ tầng hoặc tính bất định của benchmark thật.

## 3. Tuple cạnh có cả hướng và thời gian

Gold gồm ba tuple `(subject, relation, object, from, to)`. Contract dùng khoảng nửa mở `[from,to)` và exact-match cả năm trường. Một cạnh đảo hướng hoặc sai `to` không được tính là đúng chỉ vì hai node giống nhau.

Predictions chứa một tuple lặp; contract bài chấm trên **tập tuple duy nhất**. Còn bốn predictions duy nhất, hai đúng: precision 2/4 = 50%, recall 2/3 ≈66,7%. Đây không đo truth ở đời thực: gold vẫn cần thẩm định theo nguồn. Nếu ứng dụng chấp nhận temporal overlap thay exact-match thì phải định nghĩa metric khác trước, không sửa luật sau khi thấy điểm thấp.

## Ví dụ chạy được

```python
# kernel-completion-example
attempts = [("a1", 4), ("a2", 6), ("a1", 4), ("a3", None)]
ledger = {}
for attempt, amount in attempts:
    if attempt in ledger and ledger[attempt] != amount:
        raise ValueError("conflicting billable attempt")
    ledger[attempt] = amount
known = sum(v for v in ledger.values() if v is not None)
unknown = sum(v is None for v in ledger.values())
assert (known, unknown) == (10, 1)

# Rows: (route, workload, p95_ms, cost_units, freshness_seconds, quality).
measurements = [("vector", "W1", 400, 6, 5, .96),
                ("graph-fresh", "W1", 800, 8, 10, .97),
                ("vector", "W2", 100, 5, 5, .70),
                ("graph-fresh", "W2", 200, 8, 10, .99),
                ("graph-stale", "W2", 150, 7, 40, .99)]
feasible = [(route, workload) for route, workload, p95, cost, age, quality in measurements
            if p95 <= 600 and cost <= 10 and age <= 30 and quality >= .9]
assert feasible == [("vector", "W1"), ("graph-fresh", "W2")]

gold = {("A", "USES", "B", 0, 5), ("B", "DEPENDS", "C", 0, 5),
        ("D", "USES", "C", 3, 8)}
predicted = [("A", "USES", "B", 0, 5), ("B", "DEPENDS", "C", 0, 5),
             ("B", "DEPENDS", "C", 0, 5), ("B", "USES", "A", 0, 5),
             ("D", "USES", "C", 3, 9)]
unique = set(predicted)
true_positive = len(gold & unique)
quality = {"precision": true_positive / len(unique), "recall": true_positive / len(gold)}
assert quality == {"precision": .5, "recall": 2/3}
RESULTS = {"G7": {"known_units": known, "unknown_attempts": unknown},
           "G18": feasible, "G29": quality}
```

## Thực hành và expected mở rộng

Đổi giá bản lặp a1 thành 5: phải conflict; không cộng bản lặp thành một hóa đơn mới. Đổi freshness của graph-fresh W2 thành 31: không còn route hợp lệ cho W2; phải báo thiếu phương án, không mặc định graph thắng. Đổi cạnh cuối prediction thành gold đúng: tính lại precision/recall sau dedup và ghi vì sao hướng/time vẫn cần giữ.

Đạt khi báo **subtotal biết được và phần chưa biết**, chọn đúng hai route, tính đúng 2/4 và 2/3, đồng thời không gọi bảng giả là benchmark production. Thêm khoảng 60 phút ngoài phiên focus để viết artifact/table và kiểm các biến thể.

## Khi nào không nên dùng

Không dùng parent span total như một invoice độc lập nếu nó chỉ roll-up. Không chọn kiến trúc từ trung bình p95 hoặc metric gộp làm mất workload khó. Không dùng exact-match tuple khi gold chưa định danh entity/time rõ ràng. Graph vẫn là lựa chọn tùy nhu cầu, không phải tầng bắt buộc cho mọi ứng dụng RAG.
