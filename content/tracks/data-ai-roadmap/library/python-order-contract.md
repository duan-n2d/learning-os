---
title: Python contracts for incoming orders
summary: Preserve order identity and separate bad amounts from harmless retries.
category: 1 · Python, SQL and statistics
level: beginner
minutes: 6
order: 1
tags: [Python, validation]
concepts: [data/data-quality, data/idempotency]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/Asabeneh/30-Days-Of-Python
  - https://github.com/EbookFoundation/free-programming-books
---

# Python contracts for incoming orders

A kiosk loses its connection after sending an order. On reconnect it sends the same receipt again. What should the shop count if the second receipt carries a different price?

This is the first of 21 sessions. Start with basic arithmetic and a local Python interpreter. In each session, predict the result, run the example, then change one input and justify the new result. Keep the failing case in your notes. By the final chapter you will use those same checks to decide whether an assistant can support a claim about the shop.

## Objectives

- Turn a business rule into explicit Python checks for identity and amount.
- Account for every input row and show why replay leaves revenue unchanged.

## Concepts

A **contract** says what a value means before you compute with it. Treat the order ID as an opaque string. The shop issues both `"04"` and `"4"`, so converting IDs to integers loses information. Amounts arrive as nonnegative integer cents in a single currency. Zero represents a promotional order. A missing value means the amount is unknown.

A Python dictionary can bind each ID to its accepted amount. A loop visits one delivery at a time, and a conditional decides whether to store it. Membership tests answer “have we seen this ID?” even when its amount is zero. Keep counts by disposition so a rejected row cannot silently disappear from the audit.

Read `for key, cents in batch` as unpacking each pair into two variables. `orders[key] = cents` stores the amount. The separate `Counter` starts unseen categories at zero, so `+= 1` can record a decision the first time it occurs. An `assert` stops the exercise if its condition is false.

## Worked example

The first receipt for `"04"` says 250 cents. An identical retry carries no new information. A third delivery says 275. This feed has no revision numbers, so retain 250, flag a conflict and hold publication for review. A different policy could quarantine both versions. Either way, guessing which price is newer from arrival order makes replay sensitive to transport timing.

## Local lab

Throughout this track, save each Python block in a fresh file and run `python lab.py` with Python 3.11+ and assertions enabled. All inputs are synthetic. No downloads, accounts or network calls are needed.

**Input.** Classify these six deliveries. Predict the accepted keys before running the loop.

```python
from collections import Counter

rows = [("04", 250), ("04", 250), ("04", 275),
        ("4", 0), ("5", None), ("6", True)]
orders = {}

def ingest(batch):
    counts = Counter()
    for key, cents in batch:
        if (not isinstance(key, str) or not key.strip()
                or type(cents) is not int or cents < 0):
            counts["invalid"] += 1
        elif key in orders:
            counts["retry" if orders[key] == cents else "conflict"] += 1
        else:
            orders[key] = cents
            counts["accepted"] += 1
    return counts

first = ingest(rows)
assert first == {"accepted": 2, "retry": 1, "conflict": 1, "invalid": 2}
assert sum(first.values()) == len(rows)
assert ingest(rows)["accepted"] == 0
assert orders == {"04": 250, "4": 0}
print(sum(orders.values()))
```

**Expected output.** `250` cents after both passes. The assertions check identity, row accounting and an idempotent result. The counters themselves describe each pass separately. Try replacing `True` with `1` and predict which assertions need to change.

## Failure mode

A boolean passes `isinstance(True, int)` in Python. A permissive check would quietly add one cent. Checking the exact type is deliberate for this narrow input format.

## Check

Would `if orders.get(key)` detect every retry?

**Answer.** No. The stored amount for `"4"` is zero, which is false in a condition. Test the key directly.

## Ghi nhớ

Giữ nguyên mã đơn dạng chuỗi. Đơn có giá trị bằng không vẫn hợp lệ. Khi hai bản ghi cùng mã nhưng khác số tiền, hãy tách riêng để kiểm tra trước khi công bố doanh thu.

## Links

[30-Days-Of-Python](https://github.com/Asabeneh/30-Days-Of-Python) · [free-programming-books](https://github.com/EbookFoundation/free-programming-books) (reference-only)

Next → [SQL joins at the right grain](/library/data-ai-roadmap/sql-order-grain)
