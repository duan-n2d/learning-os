---
title: Choosing a decision threshold
summary: Trade false positives against missed repeats under a review budget.
category: 5 · Prediction, evaluation and MLOps
level: intermediate
minutes: 6
order: 14
tags: [classification, validation]
concepts: [ai/evaluation, ai/responsible-ai]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/ageron/handson-ml3
  - https://github.com/DataTalksClub/machine-learning-zoomcamp
---

# Choosing a decision threshold

A team can manually inspect three predicted repeats per shift to check its forecasting process. Missing an actual repeat costs four review points, and reviewing a false alarm costs one. How should a probability turn into a queue?

## Objectives

- Build confusion counts at two thresholds and calculate precision and recall.
- Select a feasible validation policy and keep the final test set untouched.

## Concepts

A threshold maps a score to a positive decision. Here use `score >= threshold`, so ties enter the queue together. A true positive (TP) is a flagged repeat. A false positive (FP) consumes a slot without a repeat. A false negative (FN) is a missed repeat, and a true negative (TN) is a correctly unflagged nonrepeat.

Precision is the share of flagged cases that repeat, `TP / (TP + FP)`. Recall is the share of actual repeats flagged, `TP / (TP + FN)`. When a denominator is zero, report the measure as undefined. A capacity limit applies to all flagged cases. A cost score and a capacity constraint answer different questions, so calculate both.

## Worked example

Validation scores descend from 0.90 to 0.10. The top three outcomes are yes, no, yes. At threshold 0.60, precision is 2/3. One more repeat lies below the threshold, giving recall 2/3 too. Lowering the threshold to 0.40 admits two more buyers, only one of whom repeats. Recall reaches one and precision drops to 3/5. The lower threshold saves three cost points but adds two reviews beyond capacity.

## Local lab

**Input.** Use six out-of-sample predictions from a validation period with fully mature labels. Compute the threshold decision before revealing any final test period. Consider only the three candidate thresholds below.

```python
cases = [(0.90, 1), (0.75, 0), (0.60, 1),
         (0.50, 0), (0.40, 1), (0.10, 0)]

def counts(t):
    tp = sum(s >= t and y == 1 for s, y in cases)
    fp = sum(s >= t and y == 0 for s, y in cases)
    fn = sum(s < t and y == 1 for s, y in cases)
    tn = len(cases) - tp - fp - fn
    return tp, fp, fn, tn

assert counts(0.60) == (2, 1, 1, 2)
assert counts(0.40) == (3, 2, 0, 1)
choices = []
for t in (0.90, 0.60, 0.40):
    tp, fp, fn, tn = counts(t)
    if tp + fp <= 3:
        choices.append((fp + 4*fn, t))
assert min(choices) == (5, 0.60)
print(min(choices))
```

**Expected output.** `(5, 0.6)` for cost and chosen threshold. Raise capacity to five. The new best pair among these candidates is `(2, 0.4)`. State which assumption changed when writing the decision memo.

## Failure mode

A threshold fitting three cases today may select twenty tomorrow. For a hard limit, add a deterministic top-three rule with a documented tie breaker, then validate the combined policy. Monitor queue length as well as precision.

## Check

Can the team use the final test period to pick between tied policies and still call it untouched?

**Answer.** No. Break ties using a predeclared rule or another validation period. Reusing the test outcomes creates selection bias.

## Ghi nhớ

Ghi rõ cách xử lý điểm bằng ngưỡng. Tính cả chi phí sai và số ca cần xem xét. Chỉ dùng tập kiểm thử cuối sau khi đã chốt chính sách.

## Links

[handson-ml3](https://github.com/ageron/handson-ml3) · [machine-learning-zoomcamp](https://github.com/DataTalksClub/machine-learning-zoomcamp) (reference-only)

Next → [MLOps checks before promotion](/library/data-ai-roadmap/mlops-parity)
