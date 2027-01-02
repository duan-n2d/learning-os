---
title: Clustering buyers with comparable units
summary: Compute a k-means update and test how changing units moves the boundary.
category: 4 · EDA, feature engineering and clustering
level: intermediate
minutes: 6
order: 12
tags: [clustering, k-means]
concepts: [ai/evaluation, ai/data-leakage]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/ageron/handson-ml3
  - https://github.com/tiepvupsu/ebookMLCB
  - https://github.com/microsoft/ML-For-Beginners/blob/main/translations/vi/README.md
---

# Clustering buyers with comparable units

A clustering notebook groups a frequent low-spend buyer with someone who shops once a month. When an analyst switches from cents to a larger currency unit, the buyer changes groups. Which grouping should be trusted?

## Objectives

- Compute one k-means assignment and centroid update by hand.
- Explain the role of feature scales and challenge an unstable segment interpretation.

## Concepts

Represent each buyer as two coordinates measured over the same fixed window, visit count and total spend in cents. K-means assigns each point to its nearest center by squared Euclidean distance and then replaces each center with its group's coordinate-wise mean. Repeat until assignments stabilize or a chosen iteration budget expires. With different initial centers the algorithm may settle on different solutions.

Distance expresses a choice about what differences matter. A gap of 100 cents contributes 10,000 squared units. A gap of eight visits contributes 64. Dividing cents by 100 says that one hundred cents should count like one visit on this scale. Pick a scale using domain reasoning or learn it from the training sample. Freeze it for subsequent assignments.

## Worked example

Use A at `(1, 100)` and B at `(9, 400)` as initial centers. C is `(8, 150)`. Raw squared distances from C are `49 + 2500 = 2549` to A and `1 + 62500 = 62501` to B. C joins A. After dividing spend by 100, distances become 49.25 to A and 7.25 to B. C's frequent visits now dominate its assignment.

## Local lab

**Input.** Use the same three points and two starting centers. Compute one iteration in each coordinate system. Include a deterministic tie rule and reject empty groups in this exercise.

```python
points = [(1, 100), (9, 400), (8, 150)]

def step(scale):
    x = [(visits, cents/scale) for visits, cents in points]
    centers = x[:2]
    def distance(p, q):
        return sum((a-b)**2 for a, b in zip(p, q))
    labels = [min(range(2), key=lambda i: (distance(p, centers[i]), i))
              for p in x]
    groups = [[p for p, k in zip(x, labels) if k == i] for i in range(2)]
    assert all(groups)
    means = [tuple(sum(col)/len(g) for col in zip(*g)) for g in groups]
    return labels, means

assert step(1) == ([0, 1, 0], [(4.5, 125), (9, 400)])
assert step(100) == ([0, 1, 1], [(1, 1), (8.5, 2.75)])
print(step(100))
```

**Expected output.** `([0, 1, 1], [(1.0, 1.0), (8.5, 2.75)])`. Convert the second center back to cents. Its mean spend is 275. Try swapping center order and compare membership rather than numeric labels.

## Failure mode

Calling the second group “loyal customers” invents a motive. The exercise measures visits and spend over one window. Check membership across time windows and initializations, then describe observable differences.

## Check

Can a smaller sum of squared distances after rescaling prove the new model is better?

**Answer.** No. Changing units changes the objective's numerical scale. Compare candidate solutions in a shared space and assess their usefulness for a stated task.

## Ghi nhớ

Đơn vị đo ảnh hưởng trực tiếp đến khoảng cách. Cố định cách chuẩn hóa, kiểm tra độ ổn định của nhóm và tránh suy diễn động cơ từ nhãn cụm.

## Links

[handson-ml3](https://github.com/ageron/handson-ml3) · [ebookMLCB](https://github.com/tiepvupsu/ebookMLCB) · [ML-For-Beginners (Tiếng Việt)](https://github.com/microsoft/ML-For-Beginners/blob/main/translations/vi/README.md) (reference-only)

Next → [Forecasting repeat purchases with a baseline](/library/data-ai-roadmap/prediction-baseline)
