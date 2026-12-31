---
title: Spark partitions and partial totals
summary: Trace a shuffle and combine uneven partitions without bias.
category: 2 · Spark, Kafka, CDC and dbt orchestration
level: intermediate
minutes: 6
order: 4
tags: [Spark, aggregation]
concepts: [data/data-quality, data/streaming]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/databricks/LearningSparkV2
  - https://github.com/spark-examples/pyspark-examples
---

# Spark partitions and partial totals

A daily order job fits on one laptop until the winter sale. You can split the file into pieces, but one piece contains most of the large orders. Can workers compute a single correct average without shipping every row to the driver?

## Objectives

- Trace a Spark aggregation through local work, a shuffle and a final reduction.
- Choose partial state that survives a change in partition layout.

## Concepts

A **partition** is a piece of a distributed dataset that a task can process. A row filter can keep working locally. To combine all sales for the same shop, partial results from different partitions must meet. A **shuffle** redistributes data by key. With an aggregate such as sum, each worker can often combine many rows before this exchange.

Imagine a Spark DataFrame of paid orders with validated, non-null cents. The expression `orders.groupBy("shop").agg(sum("cents"), count("*"))` uses Spark SQL aggregation functions. On a Spark installation you could inspect the plan for partial aggregates, an exchange and a final aggregate. The local lab models the arithmetic only. A real plan also depends on partitioning and optimization.

## Worked example

A north shop has one order for 900 cents in partition A and three orders for 100 cents each in B. Averaging local means gives 500 cents. The customer who spent 900 now has the same weight as three other customers together. Instead emit `(900, 1)` and `(300, 3)`. Addition gives `(1200, 4)` and division gives 300.

For a batch or a bounded streaming window, these pairs can be combined in any grouping because integer addition is associative. Replaying a pair twice still inflates both components. Deduplicate deliveries before this stage.

## Local lab

**Input.** Two partitions also carry one south sale each. Count how many summaries move to the reduce step and compare against a single-partition run.

```python
from collections import defaultdict

parts = [[("N", 900), ("S", 40)],
         [("N", 100), ("N", 100), ("N", 100), ("S", 80)]]

def partial(rows):
    state = defaultdict(lambda: (0, 0))
    for shop, cents in rows:
        total, n = state[shop]
        state[shop] = (total + cents, n + 1)
    return state

def reduce_parts(batches):
    out = defaultdict(lambda: [0, 0])
    for batch in batches:
        for key, (total, n) in partial(batch).items():
            out[key][0] += total
            out[key][1] += n
    return {k: total/n for k, (total, n) in out.items()}

assert sum(len(partial(p)) for p in parts) == 4
result = reduce_parts(parts)
assert result == reduce_parts([parts[0] + parts[1]]) == {"N": 300, "S": 60}
print(result)
```

**Expected output.** `{'N': 300.0, 'S': 60.0}`. Four summaries represent six orders. Try six singleton partitions and check whether the shuffle still saves records.

## Failure mode

A hot key can overload one reducer, especially when the aggregate collects every value in a list. Inspect the largest task and its shuffle bytes. Adding workers alone cannot split one final group into independent answers.

## Check

Can you merge two local medians with their counts using this same rule?

**Answer.** No. The pairs omit the order of values around the combined middle. Keep richer distribution information or use a documented approximation.

## Ghi nhớ

Hãy truyền tổng và số lượng theo từng cửa hàng rồi mới chia. Đổi cách phân vùng không được làm đổi kết quả. Theo dõi cả tác vụ chậm nhất khi dữ liệu phân bố lệch.

## Links

[LearningSparkV2](https://github.com/databricks/LearningSparkV2) · [pyspark-examples](https://github.com/spark-examples/pyspark-examples) (reference-only)

Next → [Kafka offsets and CDC versions](/library/data-ai-roadmap/kafka-cdc-replay)
