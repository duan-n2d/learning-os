---
title: Forecasting repeat purchases with a baseline
summary: Fit a small probability model using only outcomes available at training time.
category: 5 · Prediction, evaluation and MLOps
level: intermediate
minutes: 6
order: 13
tags: [prediction, baseline]
concepts: [ai/data-leakage, ai/evaluation]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/josephmisiti/awesome-machine-learning
  - https://github.com/DataTalksClub/machine-learning-zoomcamp
  - https://github.com/microsoft/ML-For-Beginners/blob/main/translations/vi/README.md
---

# Forecasting repeat purchases with a baseline

On the day of a first purchase, an analyst wants to forecast whether the buyer will return within 30 days. Before training a complex model, how much can the team learn from the entry channel alone?

## Objectives

- Fit a pooled baseline and a channel predictor using only mature labels.
- Score probabilities on a later cohort and define behavior for an unseen channel.

## Concepts

A label is the outcome to predict. Use one row per new buyer, a channel known at first purchase and the completed 30-day repeat indicator. A training freeze at day 60 admits first purchases on or before day 30 if their complete labels are available by day 60. Exclude later buyers even if they have already repeated. Keeping early positives while dropping unresolved negatives biases the training set.

The simplest predictor gives every buyer the training repeat frequency. A slightly richer model estimates a frequency per channel. Add one hypothetical success and one failure to each observed group to dampen extreme estimates from small samples. For an unseen channel, fall back to the pooled prediction. Document the smoothing choice before looking at the test scores.

## Worked example

Web contributes two successes among two buyers, and store contributes none among two. The pooled baseline is 0.5. The smoothed estimates are `(2+1)/(2+2) = 0.75` and `(0+1)/(2+2) = 0.25`. A later web success incurs squared error `(0.75 - 1)² = 0.0625`. A confident web failure would instead cost 0.5625. The Brier score averages these squared errors over binary outcomes. Lower is better.

## Local lab

**Input.** Day numbers share a UTC origin. Labels become available at day + 30 in this toy history. Freeze training at 60, make predictions for days 61–63 and evaluate at day 100.

```python
history = [(1, "web", 1), (2, "web", 1), (10, "store", 0),
           (30, "store", 0), (50, "web", 0)]
train = [(c, y) for day, c, y in history if day + 30 <= 60]
base = sum(y for _, y in train) / len(train)

def predict(channel):
    labels = [y for c, y in train if c == channel]
    return (sum(labels)+1)/(len(labels)+2) if labels else base

test = [(61, "web", 1), (62, "store", 0), (63, "fair", 1)]
assert all(60 < d and d + 30 <= 100 for d, _, _ in test)
def brier(model):
    return sum((model(c)-y)**2 for _, c, y in test)/len(test)

assert len(train) == 4 and predict("fair") == 0.5
assert brier(predict) == 0.125 and brier(lambda c: base) == 0.25
print(brier(predict), brier(lambda c: base))
```

**Expected output.** `0.125 0.25`. Flip the web test outcome to zero. The channel model now scores about 0.292, worse than the baseline. Three observations offer little evidence about future performance.

## Failure mode

A random split can let future buying patterns influence earlier forecasts. Use rolling time cutoffs and allow labels to mature before each fit. Reserve a final later period for evaluation after model choices are frozen.

## Check

Can the day-50 buyer train this model if they repeated on day 51?

**Answer.** No. Apply the same maturity rule regardless of the eventual outcome.

## Ghi nhớ

Chỉ huấn luyện trên người mua đã đủ thời gian quan sát. So sánh với dự báo đơn giản ở giai đoạn sau và chuẩn bị phương án cho kênh chưa từng xuất hiện.

## Links

[awesome-machine-learning](https://github.com/josephmisiti/awesome-machine-learning) · [machine-learning-zoomcamp](https://github.com/DataTalksClub/machine-learning-zoomcamp) · [ML-For-Beginners (Tiếng Việt)](https://github.com/microsoft/ML-For-Beginners/blob/main/translations/vi/README.md) (reference-only)

Next → [Choosing a decision threshold](/library/data-ai-roadmap/threshold-cost)
