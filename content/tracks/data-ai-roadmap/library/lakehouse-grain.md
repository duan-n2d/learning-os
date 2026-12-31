---
title: Lakehouse layers and order history
summary: Trace a correction from immutable deliveries to one daily total.
category: 3 · Lakehouse tables and semantic metrics
level: intermediate
minutes: 6
order: 7
tags: [Bronze, Silver, Gold]
concepts: [data/lakehouse, data/parquet]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/DataExpert-io/data-engineer-handbook
  - https://github.com/igorbarinov/awesome-data-engineering
---

# Lakehouse layers and order history

A warehouse clerk corrects the sale date on a receipt. Finance wants yesterday’s total fixed, while an auditor wants to see the original delivery. Which table should each person read?

## Objectives

- Specify the grain and retention purpose of three lakehouse layers.
- Recompute a daily aggregate when one order crosses a partition boundary.

## Concepts

A lakehouse combines data files with table management and query access. A columnar format such as Parquet lets a reader select columns, while a table format can coordinate which files form a consistent view. The choice of file format does not define the business meaning of a row.

Use three logical layers. **Bronze** records one row per delivery with source, position and ingestion time. **Silver** resolves identities and versions into one current state per order. **Gold** answers a specific question, here paid cents per UTC day. Keep a version trail back to Bronze so that a reader can explain a correction. Replaying a stored Bronze slice should reuse its delivery IDs.

## Worked example

Three delivery IDs carry order A version 1, a retry of the same version and order B version 1. A contributes 300 cents on day 1 and B contributes 200 on day 2. Later A version 2 moves to day 2 and costs 350 cents. Bronze gains one delivery. Silver still has two keys. Gold should lose the day 1 row entirely and show 550 on day 2.

This sparse Gold table omits days with no paid orders. A complete date series for a chart would require a calendar join and a separate check that each missing date was fully ingested.

## Local lab

**Input.** Feed four full-state records to a simple reducer. In this fixture version ties have identical payloads. Reject conflicting ties before using this reducer on a broader feed.

```python
rows = [("d1", "A", 1, 1, 300), ("d2", "A", 1, 1, 300),
        ("d3", "B", 1, 2, 200), ("d4", "A", 2, 2, 350)]

def project(deliveries):
    bronze = {row[0]: row[1:] for row in deliveries}
    silver = {}
    for key, version, day, cents in bronze.values():
        if key not in silver or version > silver[key][0]:
            silver[key] = (version, day, cents)
    gold = {}
    for _, day, cents in silver.values():
        gold[day] = gold.get(day, 0) + cents
    return len(bronze), len(silver), gold

assert project(rows[:3]) == (3, 2, {1: 300, 2: 200})
assert project(rows) == project(rows * 2) == (4, 2, {2: 550})
print(project(rows))
```

**Expected output.** `(4, 2, {2: 550})`. Reverse the input. The latest source version should still win. Explain why stable delivery IDs and stable order IDs solve different duplication problems.

## Failure mode

An incremental merge that only upserts nonempty aggregate rows leaves a stale day 1 total. Record both affected partitions from the before and after images. Replace each partition, including a deletion when its result is empty.

## Check

Can the auditor reconstruct the original amount from current Silver alone?

**Answer.** No. Silver retained 350. The original 300 is recoverable from Bronze or an explicitly retained historical version.

## Ghi nhớ

Bronze lưu từng lần nhận, Silver giữ trạng thái theo mã đơn và Gold trả lời một câu hỏi cụ thể. Khi đổi ngày bán phải tính lại cả ngày cũ, kể cả khi ngày đó không còn đơn.

## Links

[data-engineer-handbook](https://github.com/DataExpert-io/data-engineer-handbook) · [awesome-data-engineering](https://github.com/igorbarinov/awesome-data-engineering) (reference-only)

Next → [Reading Iceberg and Delta snapshots](/library/data-ai-roadmap/iceberg-delta-versions)
