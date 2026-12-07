# B5 question semantic review

B5 Monitoring and Optimization source bank: 48 + 53 = 101 questions. The checker compared all 101 against 401 prior Databricks questions and cross-compared the new stems.

## Mechanical checks

- Exact normalized duplicate stems: 0.
- Stable question ID collisions against existing banks: 0.
- Quotas: Monitoring 5/23/20 difficulty, 40 single + 8 multi; Optimization 5/26/22 difficulty, 45 single + 8 multi.
- Correct-answer positions are balanced (Monitoring 10 each; Optimization 12/11/11/11).
- The 193 lexical pairs in `practice/runtime-evidence/b5-question-review.json` are similarity candidates, not a duplicate verdict.

## Semantic overlaps found and resolved

- Monitoring Q3 previously repeated the B2 raw-count-to-category reconciliation objective. Replaced with a measured SLO error-budget calculation (99.5% over 30 days = 216 minutes).
- Monitoring Q36 previously repeated the B4 legal-hold/erasure handling objective. Replaced with alert-cardinality control while preserving drill-down diagnostics.
- Monitoring Q37 previously repeated B4 physical deletion/retention evidence. Replaced with missing telemetry vs stale displayed health state.
- Monitoring Q45 and Optimization Q12 both targeted scan/selectivity/data-skipping diagnosis. Replaced Monitoring Q45 with threshold flapping and hysteresis.
- Optimization Q44 had overlapped the B3 Python UDF optimization prompt. Replaced with checking physical scan reuse for repeated CTE consumers.
- Optimization Q9 and Q43 share file-scan terminology but test different decisions: data-skipping/selectivity evidence versus tiny-file planning overhead.
- Optimization Q10 and Q20 both mention layout cost but test distinct workload trade-offs: rare-read clustering benefit versus frequent MERGE rewrite amplification.
- Monitoring Q17 timeline fields and Q24 auditable billing dimensions share generic audit language but their outputs and evidence are different.

## Editorial review boundary

The checker stores every lexical candidate for audit. Focused manual review addressed the high-risk pairs identified from question intent and all prior known overlaps. Remaining low-similarity and cross-bank candidates are not mechanically certified as semantically unique by a string metric; any later question-pool acceptance should rerun this review against the then-current bank.

No question IDs in earlier banks were changed. This is source-only; no seed or deploy was run.
