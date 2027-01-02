---
title: A semantic contract for repeat buyers
summary: Define the eligible population, check the day-30 boundary and preserve an empty denominator.
category: 3 · Lakehouse tables and semantic metrics
level: intermediate
minutes: 6
order: 9
tags: [metrics, BI]
concepts: [data/semantic-layer, data/sql-querying]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/DataWithBaraa/sql-ultimate-course
  - https://github.com/DataTalksClub/data-engineering-zoomcamp
---

# A semantic contract for repeat buyers

A dashboard says a shop has a 100% repeat rate. The shop opened yesterday. Which buyer has actually had a full thirty days to return?

## Objectives

- Define `ru1_conversion_rate_30d` v1 at buyer grain with an explicit UTC cutoff.
- Test maturity, cancellation, boundary times and an empty cohort before publishing a ratio.

## Concepts

A semantic layer gives BI readers one shared rule for slicing a measure. Fix the observation cutoff at `2026-03-01T00:00:00Z`, inclusive. Resolve one state per order from changes available by that instant. Include completed, uncanceled orders whose purchase times are at or before the cutoff. Assume complete buyer history. If history is truncated, label first-observed buyers separately.

Let `t0` be the buyer's earliest qualifying purchase across all history. Attribute a cohort using that first purchase before filtering by cohort date. A new buyer is eligible once `t0 + 30 days <= cutoff`. Count the buyer once in the numerator if a distinct qualifying order falls in `(t0, t0 + 30 days]`. A simultaneous purchase cannot qualify. Each day means 24 hours in UTC.

## Worked example

A first buys on January 30 and returns exactly at midnight March 1. B first buys January 29, then cancels the only later order. C starts January 31 and returns the next day. A and B have complete windows. A alone repeats. Even a known early repeat does not admit C to the denominator. Counting C early would favor fast repeaters.

## Local lab

**Input.** Each tuple represents a distinct order in a resolved snapshot. Use integer UTC day offsets from the cutoff. Zero means exactly midnight at cutoff. A false flag represents cancellation.

```python
rows = [("A", -30, True), ("A", 0, True),
        ("B", -31, True), ("B", -1, False),
        ("C", -29, True), ("C", -28, True)]

def metric(snapshot):
    buyers = {}
    for buyer, day, valid in snapshot:
        if valid and day <= 0:
            buyers.setdefault(buyer, []).append(day)
    repeats = eligible = 0
    for dates in buyers.values():
        first = min(dates)
        if first + 30 <= 0:
            eligible += 1
            repeats += any(first < d <= first + 30 for d in dates)
    return repeats, eligible, repeats / eligible if eligible else None

assert metric(rows) == (1, 2, 0.5)
assert metric(rows[-2:]) == (0, 0, None)
assert metric([("D", -31, True), ("D", 0, True)]) == (0, 1, 0)
print(metric(rows))
```

**Expected output.** `(1, 2, 0.5)`. Add a third A order inside the window. The numerator must stay one. In SQL, divide `1.0 * SUM(repeats)` by `NULLIF(SUM(eligible), 0)` across disjoint cohorts.

## Failure mode

Filtering to February orders before finding first purchases can turn returning customers into new ones. Compute first purchase from full history first. Pin the snapshot so a later cancellation cannot silently rewrite this report.

## Check

What should BI show for a slice containing only C?

**Answer.** Zero eligible buyers and a null rate. Display “no mature buyers” to distinguish it from a measured zero.

## Ghi nhớ

Mỗi người mua chỉ được tính một lần. Bỏ đơn đã hủy, chờ đủ 30 ngày và tính cả lần mua lại đúng hạn cuối. Mẫu số bằng không thì tỷ lệ là NULL.

## Links

[sql-ultimate-course](https://github.com/DataWithBaraa/sql-ultimate-course) · [data-engineering-zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp) (reference-only)

Next → [EDA when measurements disappear](/library/data-ai-roadmap/eda-missingness)
