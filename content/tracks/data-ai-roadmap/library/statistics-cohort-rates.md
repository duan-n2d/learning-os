---
title: Statistics for unequal cohorts
summary: Use counts and uncertainty to challenge a persuasive percentage.
category: 1 · Python, SQL and statistics
level: beginner
minutes: 6
order: 3
tags: [statistics, cohorts]
concepts: [ai/evaluation, data/semantic-layer]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/jakevdp/PythonDataScienceHandbook
  - https://github.com/microsoft/Data-Science-For-Beginners
  - https://github.com/microsoft/Data-Science-For-Beginners/blob/main/translations/vi/README.md
---

# Statistics for unequal cohorts

One channel celebrates a repeat rate of 80%. Another reports 50%. The first sent five buyers and the second sent a hundred. What belongs on the summary card?

## Objectives

- Combine buyer counts across disjoint cohorts and explain the weight of each cohort.
- Quantify sampling uncertainty and identify a claim the data cannot support.

## Concepts

A cohort groups people by a shared entry condition, such as the channel of their first completed purchase. Give each buyer one channel and the same complete observation window. Each contributes a binary outcome, one if they repeated and zero otherwise. The sample proportion is the mean of those indicators.

When the question concerns a random buyer, each buyer gets one vote. When it concerns a typical channel, you might give every channel equal weight. Those estimands, the quantities being estimated, differ even with perfect records.

To describe sampling noise, assume independent buyers and a common repeat probability within each channel. A Wilson interval uses an adjusted center and a half-width that depends on sample size. At roughly 95% confidence use `z = 1.96`. With repeated samples under the assumptions, the procedure aims to cover the population proportion about 95% of the time. It cannot correct a biased selection process.

## Worked example

Four of five kiosk buyers repeated. Fifty of a hundred web buyers repeated. The equally weighted channel mean is `(0.8 + 0.5) / 2 = 0.65`. The buyer-level result pools 54 successes across 105 trials, about 51.4%. Web buyers dominate because they account for 100 of the 105 observations. Keeping numerator and denominator makes this calculation possible after aggregation.

## Local lab

**Input.** Use those two success and trial counts. Before running the code, decide which channel should have the wider interval. Change the kiosk counts to 80 of 100 as a sensitivity check.

```python
from math import sqrt

def wilson(k, n):
    assert 0 <= k <= n and n > 0
    z = 1.96
    p = k / n
    d = 1 + z**2 / n
    center = (p + z**2 / (2*n)) / d
    half = z * sqrt(p*(1-p)/n + z**2/(4*n*n)) / d
    return center - half, center + half

a, b = wilson(4, 5), wilson(50, 100)
pooled = (4 + 50) / (5 + 100)
assert a[1] - a[0] > b[1] - b[0]
assert a[0] < 0.5 < a[1]
assert round(pooled, 3) == 0.514
print(round(pooled, 3), tuple(round(x, 2) for x in a))
```

**Expected output.** `0.514 (0.38, 0.96)`. The wide range warns against a firm ranking. Increasing kiosk volume at the same observed rate narrows that range.

## Failure mode

A marketing team might infer that moving buyers to the kiosk would increase repeats. Channel selection could reflect prior intent or location. Investigate how buyers entered each group before proposing a causal experiment.

## Check

Can two regional rates be pooled if the same buyer appears in both regions?

**Answer.** First assign one region per buyer or deduplicate at buyer grain. Otherwise the proposed weights count some people twice and the independence assumption becomes suspect.

## Ghi nhớ

Muốn tính tỷ lệ chung cho người mua, hãy cộng tử số và mẫu số của các nhóm không trùng nhau. Mẫu nhỏ dễ dao động và chênh lệch quan sát được chưa chứng minh quan hệ nhân quả.

## Links

[PythonDataScienceHandbook](https://github.com/jakevdp/PythonDataScienceHandbook) · [Data-Science-For-Beginners](https://github.com/microsoft/Data-Science-For-Beginners) · [Data-Science-For-Beginners (Tiếng Việt)](https://github.com/microsoft/Data-Science-For-Beginners/blob/main/translations/vi/README.md) (reference-only)

Next → [Spark partitions and partial totals](/library/data-ai-roadmap/spark-partial-totals)
