---
title: EDA when measurements disappear
summary: Profile missing values by source and measure sensitivity to an extreme purchase.
category: 4 · EDA, feature engineering and clustering
level: intermediate
minutes: 6
order: 10
tags: [EDA, missingness]
concepts: [data/data-quality, ai/data-leakage]
language: en
export_license: MIT
source_use: reference-only
source_urls:
  - https://github.com/academic/awesome-datascience
  - https://github.com/jakevdp/PythonDataScienceHandbook
  - https://github.com/microsoft/Data-Science-For-Beginners/blob/main/translations/vi/README.md
---

# EDA when measurements disappear

The median basket hardly changes, but average revenue jumps after a new store connects its till. A manager suspects a successful promotion. Before testing that story, find out which purchases made it into the calculation.

## Objectives

- Profile completeness by feed and compare robust and sensitive measures of center.
- State a data limitation and design a follow-up check without deleting inconvenient observations.

## Concepts

Exploratory data analysis (EDA) starts with a unit of observation and a question. Here the unit is a paid order and the question is how much customers spent. An observed zero may be a voucher purchase. A missing amount means the till reported an order without usable money data. Treating the two alike changes both revenue and order counts.

Profile row counts, missing fractions and the range by source before pooling. The mean uses every value and reacts strongly to extremes. The median uses order position. Reporting both helps you spot a long tail, but neither recovers missing values without assumptions about how the gaps arose.

## Worked example

A web feed sends amounts of 0, 200, 300 and 500 cents. A till sends 200, a missing amount, another missing amount and 9,000. Five ordinary measurements and one large purchase survive. The sorted middle pair is 200 and 300, so the observed median is 250. The observed sum is 10,200 and the mean is 1,700. Across all eight rows the missing fraction is 25%, entirely concentrated in the till.

A useful first chart is a count of observed and missing orders by source. A second chart could show observed amounts with a separate label for the largest purchase. Keeping an extreme value visible invites investigation of cents versus whole currency units.

## Local lab

**Input.** Compare the complete cases to two deliberately different sensitivity scenarios. Consider missing amounts of zero, then of 500 cents each. Neither assumption is a correction.

```python
from statistics import mean, median

feeds = {"web": [0, 200, 300, 500], "till": [200, None, None, 9000]}
rates = {k: v.count(None)/len(v) for k, v in feeds.items()}
all_rows = feeds["web"] + feeds["till"]
seen = [x for x in all_rows if x is not None]
scenarios = [mean(fill if x is None else x for x in all_rows)
             for fill in (0, 500)]
assert rates == {"web": 0, "till": 0.5}
assert len(seen) == 6 and mean(seen) == 1700
assert median(seen) == 250 and scenarios == [1275, 1400]
print(median(seen), scenarios)
```

**Expected output.** `250.0 [1275, 1400]`. Sketch the mean again with the 9,000-cent order set aside. It drops to 240 among five observed orders. Ask for that receipt's unit and the till's missing-field logs before proposing a cleanup.

## Failure mode

Filtering with `if x` removes the voucher along with missing amounts. A later model can also leak information if you estimate an imputation value across future periods. Learn any replacement rule on training data alone.

## Check

Does the wide gap between the mean and median prove the till is faulty?

**Answer.** No. A legitimate bulk purchase can produce the same pattern. Check the transaction and feed contract before changing it.

## Ghi nhớ

Phân biệt số không với dữ liệu thiếu. Xem tỷ lệ thiếu theo từng nguồn và kiểm tra đơn lớn bất thường trước khi loại bỏ hay điền giá trị.

## Links

[awesome-datascience](https://github.com/academic/awesome-datascience) · [PythonDataScienceHandbook](https://github.com/jakevdp/PythonDataScienceHandbook) · [Data-Science-For-Beginners (Tiếng Việt)](https://github.com/microsoft/Data-Science-For-Beginners/blob/main/translations/vi/README.md) (reference-only)

Next → [Building features as of a decision](/library/data-ai-roadmap/asof-features)
