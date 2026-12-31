---
title: Orchestrating a tested dbt build
summary: Stop a flawed partition before publication and retry only the affected work.
category: 2 · Spark, Kafka, CDC and dbt orchestration
level: intermediate
minutes: 6
order: 6
tags: [dbt, orchestration]
concepts: [data/orchestration, data/data-quality]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/DataExpert-io/data-engineer-handbook
  - https://github.com/DataTalksClub/data-engineering-zoomcamp
---

# Orchestrating a tested dbt build

The morning report should display yesterday’s validated total by 08:00. At 07:58 a retry introduces a duplicate order. A green scheduler icon is little comfort if the dashboard now counts the order twice.

## Objectives

- Express a dbt model dependency and design a test that returns offending keys.
- Define the unit of retry and protect the last accepted report.

## Concepts

A dbt SQL model describes a relation. Referencing an upstream model with `{{ ref('stg_orders') }}` lets dbt resolve its relation name and understand the dependency. A directed acyclic graph orders the work. Here ingestion precedes staging, staging feeds a candidate daily aggregate, and publication waits for tests on the inputs and candidate.

The orchestrator supplies a fixed business date and input snapshot, waits for completeness and records the attempt. A retry uses the same inputs. A correction has a new snapshot ID and triggers a rebuild of the affected dates. Reading “today” inside the model can shift the date if the retry crosses midnight.

## Worked example

On April 2, stage April 1 rows A for 300 cents, B for 200 and a second B for 200. A candidate sum of 700 looks plausible. A singular dbt test can return failing rows with `select order_id from {{ ref('stg_orders') }} group by order_id having count(*) > 1`. B fails. Add a separate non-null test for IDs. Keep the existing 480-cent report visible with its prior freshness timestamp until a corrected snapshot yields 500.

## Local lab

**Input.** Model the orchestrator in Python. The first candidate violates uniqueness. A corrected version arrives, followed by a retry. Only April 1 may change. Use a dictionary replacement as a stand-in for a controlled publication step.

```python
day = "04-01"
live = {"03-31": 900, day: 480}

def build(date, rows, control_total):
    ids = [key for key, _ in rows]
    if None in ids or len(ids) != len(set(ids)):
        return "blocked"
    candidate = sum(cents for _, cents in rows)
    if candidate != control_total:
        return "blocked"
    if live.get(date) == candidate:
        return "unchanged"
    live[date] = candidate
    return "published"

clean = [("A", 300), ("B", 200)]
assert build(day, clean + [clean[1]], 500) == "blocked"
assert live[day] == 480
assert build(day, clean, 500) == "published"
assert build(day, clean, 500) == "unchanged"
assert live == {"03-31": 900, day: 500}
print(live)
```

**Expected output.** `{'03-31': 900, '04-01': 500}`. Drop B entirely and retain the independent control total. The uniqueness check passes, but reconciliation blocks publication. In a database, publish a validated staging result atomically and guard against older attempts finishing last.

## Failure mode

Running tests after replacing the public table exposes bad rows during the test interval. A dbt dependency alone does not guarantee isolation. Use separate candidate and published relations with a deliberate promotion step.

## Check

Should a delayed correction that moves an order from Monday to Tuesday rebuild Tuesday alone?

**Answer.** Rebuild both dates. Otherwise Monday retains the old contribution while Tuesday gains the new one.

## Ghi nhớ

Khóa ngày xử lý và phiên bản đầu vào cho từng lần chạy. Kiểm tra tính duy nhất và đối soát tổng tiền trước khi công bố. Khi lỗi, giữ kết quả đã kiểm tra và hiển thị độ mới của dữ liệu.

## Links

[data-engineer-handbook](https://github.com/DataExpert-io/data-engineer-handbook) · [data-engineering-zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp) (reference-only)

Next → [Lakehouse layers and order history](/library/data-ai-roadmap/lakehouse-grain)
