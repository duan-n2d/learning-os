---
title: Building features as of a decision
summary: Recreate what a scorer could see when events arrive late or change.
category: 4 · EDA, feature engineering and clustering
level: intermediate
minutes: 6
order: 11
tags: [features, point-in-time]
concepts: [ai/data-leakage, data/cdc]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/microsoft/Data-Science-For-Beginners
  - https://github.com/DataTalksClub/machine-learning-zoomcamp
---

# Building features as of a decision

At noon a model scores a buyer for a service follow-up. At 14:00 the data team receives a correction to a morning order. A month later, how can an analyst reconstruct the feature the model really saw?

## Objectives

- Derive a historical feature with separate event and availability cutoffs.
- Test delayed arrivals, corrected orders and the boundary at the decision instant.

## Concepts

**Event time** says when a purchase happened. **Availability time** says when the scoring system could use a particular version. A point-in-time join takes a decision key, such as buyer plus decision time, and looks backward at available versions. A transaction can be old enough by the event clock and still unknown to the model.

Use this precise rule for one buyer. At decision hour `t`, choose the highest source version per order available strictly before `t`. Then sum uncanceled orders whose event hours lie in `[t - 6, t)`. Keep the lower endpoint and exclude the decision instant to avoid a race with simultaneous ingestion. The fixture assumes a single time zone and uninterrupted integer hours.

## Worked example

Order A occurs at 08:00 for 300 cents and arrives at 09:00. A revised amount of 350 arrives at 14:00. B occurs at 10:00 for 200 but arrives at 13:00. C occurs at 11:00 and arrives exactly at noon for 50. At noon only the original A is available. At 14:00 all three purchases are in the window, but the revised A is still excluded by the strict arrival rule. At 15:00 A has fallen outside the six-hour event window.

## Local lab

**Input.** Each row contains order ID, source version, purchase hour, availability hour and cents. Use `None` for a cancellation. Compute the three decisions, then remove all rows that arrived at or after noon to check historical invariance.

```python
rows = [("A", 1, 8, 9, 300), ("A", 2, 8, 14, 350),
        ("B", 1, 10, 13, 200), ("C", 1, 11, 12, 50)]

def prior_spend(changes, t):
    latest = {}
    for key, version, event, available, cents in changes:
        if available < t and (key not in latest or version > latest[key][0]):
            latest[key] = (version, event, cents)
    return sum(c for _, event, c in latest.values()
               if t - 6 <= event < t and c is not None)

values = [prior_spend(rows, t) for t in (12, 14, 15)]
assert values == [300, 550, 250]
assert prior_spend(rows[:1], 12) == values[0]
assert prior_spend(rows + [("B", 2, 10, 14, None)], 15) == 50
print(values)
```

**Expected output.** `[300, 550, 250]`. Change A's correction arrival to hour 13 and verify that the middle value becomes 600 while the first stays fixed.

## Failure mode

Joining against today's latest order table shows 350 at noon. Filtering by purchase date cannot undo the leak because both A versions describe the same morning. Retain availability timestamps and version history.

## Check

Why resolve versions before filtering cancellations?

**Answer.** Dropping delete records first would expose an older paid version of B. Resolve the version visible at the decision and then inspect its status.

## Ghi nhớ

Mỗi đặc trưng phải phản ánh đúng dữ liệu có thể biết lúc dự đoán. Chọn phiên bản đã đến trước thời điểm đó rồi mới lọc theo thời gian phát sinh và trạng thái đơn.

## Links

[Data-Science-For-Beginners](https://github.com/microsoft/Data-Science-For-Beginners) · [machine-learning-zoomcamp](https://github.com/DataTalksClub/machine-learning-zoomcamp) (reference-only)

Next → [Clustering buyers with comparable units](/library/data-ai-roadmap/cluster-distances)
