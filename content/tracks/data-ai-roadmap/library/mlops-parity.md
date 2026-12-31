---
title: MLOps checks before promotion
summary: Detect mismatched feature units and keep a reproducible rollback target.
category: 5 · Prediction, evaluation and MLOps
level: intermediate
minutes: 6
order: 15
tags: [MLOps, monitoring]
concepts: [ai/evaluation, data/data-quality]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/DataTalksClub/mlops-zoomcamp
  - https://github.com/josephmisiti/awesome-machine-learning
---

# MLOps checks before promotion

The scoring code runs without errors. Every returning shopper now receives a probability close to one. A model retrain is tempting, but the release changed the input adapter as well as the model.

## Objectives

- Assemble a reproducible release record and diagnose training-serving skew.
- Define a promotion gate, a rollback target and a delayed monitoring plan.

## Concepts

MLOps connects a training snapshot, feature definitions, model parameters, validation results and serving code. Store their version identifiers together with the decision policy. An artifact can be reproducible and still behave differently at serving time if another component interprets a field differently.

**Parity** checks take the same historical examples through offline and serving transformations. Compare identifiers, units, defaults and feature values before comparing predictions. A probability clipped to one can hide large input errors. Choose cases at boundaries, including zero, missing fields and typical values. Do not pass real customer records into this lab.

## Worked example

The feature contract accepts nonnegative integer cents and produces spend in currency units. For 250 cents training computes 2.5. A replacement adapter supplies 250 instead. The toy scorer uses `min(1, 0.1 + 0.1 × spend)`, so the expected 0.35 becomes 1. A record with zero cents passes through both paths unchanged. Monitoring only a zero-valued health check would miss the defect.

A useful release note might name snapshot S4, transformation cents-v1, scorer linear-v2, validation period V3 and threshold policy T1. Keep the complete previous combination available until a reviewer evaluates the evidence.

## Local lab

**Input.** Compare two candidate adapters on three frozen amounts. Use the incorrect one first. Simulate an approval decision in memory without publishing anything.

```python
from math import isclose

fixture = [0, 250, 900]
active = ("S3", "cents-v1", "linear-v1", "V2", "T1")
candidate = ("S4", "cents-v1", "linear-v2", "V3", "T1")

def offline(cents):
    return cents / 100

def score(x):
    return min(1, 0.1 + 0.1*x)

def mismatches(adapter):
    return [c for c in fixture if not isclose(offline(c), adapter(c))]

bad = mismatches(lambda c: c)
fixed = mismatches(lambda c: c * 0.01)
assert bad == [250, 900] and fixed == []
assert isclose(score(offline(250)), 0.35) and score(250) == 1
approved = False
selected = candidate if not fixed and approved else active
assert selected == active
print(bad, selected[2])
```

**Expected output.** `[250, 900] linear-v1`. Inspect 900 cents. Both paths saturate at one despite an incorrect intermediate value. Add an explicit invalid-input test to the adapter contract before considering promotion.

## Failure mode

A change in score distribution warrants investigation. Check missingness, units and cohort mix immediately. Measure Brier score by release only after the 30-day labels mature. If the adapter is faulty, propose restoring the last verified bundle for human review.

## Check

Would restoring just the old model weights guarantee parity?

**Answer.** No. The adapter could still supply cents to a model expecting currency units. Roll back the compatible bundle and rerun the fixture.

## Ghi nhớ

Đối chiếu đặc trưng trước khi so điểm dự đoán. Lưu phiên bản dữ liệu, bộ chuyển đổi và mô hình cùng nhau. Muốn đánh giá chất lượng phải chờ nhãn đủ thời gian quan sát.

## Links

[mlops-zoomcamp](https://github.com/DataTalksClub/mlops-zoomcamp) · [awesome-machine-learning](https://github.com/josephmisiti/awesome-machine-learning) (reference-only)

Next → [NLP for bilingual search](/library/data-ai-roadmap/nlp-bilingual)
