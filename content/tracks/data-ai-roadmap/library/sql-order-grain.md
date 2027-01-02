---
title: SQL joins at the right grain
summary: Reconcile order revenue before and after joining a campaign log.
category: 1 · Python, SQL and statistics
level: beginner
minutes: 6
order: 2
tags: [SQL, joins]
concepts: [data/sql-querying, data/star-schema]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/DataWithBaraa/sql-ultimate-course
  - https://github.com/DataExpert-io/data-engineer-handbook
---

# SQL joins at the right grain

A shop reports 1,200 cents in paid orders. After a campaign analyst adds a column for clicks, the same day shows 1,700 cents. No one placed another order.

## Objectives

- Diagnose a one-to-many join using row counts and a declared grain.
- Produce an order-level result that retains buyers with no recorded touch.

## Concepts

The **grain** names the entity represented by one row. In `orders` the key is an order ID. In `touches` each row records one marketing interaction. One order can have many touches. Joining on order ID produces one row for every matching pair. A left join also emits one row with missing right-hand values for each unmatched order.

Write down the measure's home grain. Cents belong to orders. Click counts can be aggregated to that grain by grouping the touch log before joining. SQL evaluates the joined rows before the final aggregate, so moving the grouping step changes what the sum sees.

## Worked example

Order A costs 500 cents and has two touches. B also costs 500 and has one. C costs 200 and has none. Trace the left join with a pencil.

| Order | Touch | Cents in joined row |
| --- | --- | ---: |
| A | email | 500 |
| A | search | 500 |
| B | email | 500 |
| C | missing | 200 |

Summing this column charges A twice. Counting distinct order IDs gives three and can conceal the problem. Check the total row count alongside the distinct count. If you need revenue by campaign later, define an allocation rule. This repair answers only how many touches accompanied each order.

## Local lab

**Input.** Run the two SQLite queries against the same in-memory receipts. Then assign one extra touch to A, bringing the log to four rows. Predict which totals should change before updating the assertions.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders(id TEXT PRIMARY KEY, cents INTEGER);
CREATE TABLE touches(id TEXT, channel TEXT);
INSERT INTO orders VALUES ('A',500), ('B',500), ('C',200);
INSERT INTO touches VALUES ('A','email'), ('A','search'), ('B','email');
""")
raw = db.execute("""
    SELECT count(*), sum(cents), sum(DISTINCT cents)
    FROM orders LEFT JOIN touches USING(id)
""").fetchone()
fixed = db.execute("""
    WITH totals AS (
        SELECT id, count(*) AS n FROM touches GROUP BY id
    )
    SELECT count(*), sum(cents), sum(coalesce(n,0))
    FROM orders LEFT JOIN totals USING(id)
""").fetchone()
assert raw == (4, 1700, 700)
assert fixed == (3, 1200, 3)
print(fixed)
```

**Expected output.** `(3, 1200, 3)` for orders, cents and touches. One extra touch should increase only the final component of the repaired result. Inspect the grouped subquery if two rows for A survive.

## Failure mode

`SUM(DISTINCT cents)` counts the 500-cent amount once across the entire group. It removes B's valid sale along with A's duplicate. Equal measurements tell you nothing about identity.

## Check

What happens if you replace the repaired left join with an inner join?

**Answer.** C disappears. You would report two orders and 1,000 cents because C has no partner in the grouped log.

## Ghi nhớ

Xác định mỗi dòng đại diện cho điều gì trước khi nối bảng. Hãy gom lượt tương tác theo mã đơn và đối chiếu cả số đơn lẫn tổng tiền.

## Links

[sql-ultimate-course](https://github.com/DataWithBaraa/sql-ultimate-course) · [data-engineer-handbook](https://github.com/DataExpert-io/data-engineer-handbook) (reference-only)

Next → [Statistics for unequal cohorts](/library/data-ai-roadmap/statistics-cohort-rates)
