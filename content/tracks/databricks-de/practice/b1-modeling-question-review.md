# B1 data-modeling question review — 2026-12-06

This accepted Professional batch contains 40 original questions: 24 easy, 14 medium and 2 hard, with 34 single-select and 6 multi-select items. The questions use synthetic scenarios and are not copied from exam items. The 131 legacy questions remain mapped for navigation but are not counted as Professional accepted content.

| Topic | Decision being tested | Correct answer and strongest distractor |
|---|---|---|
| Fact grain and key | State what one row represents and identify a unique event key | Event/composite key; sensor ID alone is not unique and loses repeated readings. |
| Order-line revenue | Choose a measure additive at line grain | Sum each line amount once; a repeated order header total multiplies revenue. |
| Average order value | Recalculate a ratio at the requested group | Total revenue / distinct orders; an unweighted average of subgroup averages changes the denominator. |
| Month-end balance | Select a valid snapshot before summing entities | Use one month-end balance per account; summing daily balances adds stock across time. |
| Campaign bridge | Represent a many-to-many association and allocation | Use a bridge and explicit allocation rule; copying full revenue to every campaign overstates totals. |
| Product/customer dimension | Preserve a one-row-per-fact lookup | Resolve the applicable dimension key; duplicate or overlapping versions multiply facts. |
| Reusable KPI | Validate grain, joins, business rules and ratio components | Keep numerator and denominator scoped consistently; summed percentages and unchecked joins distort results. |
| Materialized aggregate | Decide whether repeated work merits materialization | Check supported incremental behavior, freshness and refresh cost; a normal view does not store results. |
| Liquid clustering | Choose an evidence-based layout candidate | Benchmark observed high-cardinality filters; one partition per account can create excessive partitions. |
| Fact-to-fact combination | Prevent fan-out between order-line and payment-event facts | Aggregate each process at a compatible grain or query through shared dimensions; raw 3×2 join multiplies measures. |
| Distinct buyers | Reconcile non-additive counts across stores | Recompute the distinct set at company/month scope; summing store counts can double-count buyers. |
| Type-2 history | Join a fact to the dimension valid at event time | Use a half-open effective interval and check for overlap; choosing the newest row rewrites history. |
| Combined conversion rate | Weight subgroup rates by their denominator | Sum conversions / sum sessions; averaging percentages is only valid under restrictive equal-weight conditions. |
| Metric View measure | Represent a shared ratio with reusable components | Aggregate revenue and order count at the chosen scope, then divide; summing subgroup ratios is wrong. |
| Dimension serving shape | Serve normalized product source attributes to common analytical joins | Expose a governed hierarchy through a product dimension joined by key; preserve lineage/history instead of copying unstable labels to facts. |
| Join fan-out diagnosis | Find a many-match dimension key | Check applicable key/time uniqueness first; partitioning, materialization and display rounding do not repair logic. |
| Metric View field/measure | Separate grouping fields from aggregates | Category is a field/dimension and revenue is an aggregate measure; swapping the roles loses semantic meaning. |
| Metric governance review | Review grain, effective joins and non-additive metrics together | Validate each fact's grain and time-effective dimension match, then recalculate ratios/distinct counts at report scope. |
| Currency conversion | Make cross-currency revenue additive in a reporting currency | Use a governed rate by effective date and retain original currency; adding USD and EUR directly is meaningless. |
| Weighted unit price | Weight price by sales volume | $190 / 10 units = $19; the unweighted product-price mean ignores volume. |
| Stale as-of snapshot | Handle a missing reporting-date balance transparently | Use the latest permitted observation only under a documented staleness rule and surface stale coverage; do not silently omit or fabricate. |
| Factless visit event | Count visits that do not lead to sales | Store one deduplicated row per visit with store/date keys; a sales fact omits no-purchase visits. |
| Role-playing dates | Keep order date and ship date independently filterable | Join each date role to the calendar dimension separately; merging the keys loses which business event is being grouped. |
| Orphan foreign key | Find fact keys with no applicable dimension row | Use a left anti join and govern unknown/late members; sorting keys does not find missing matches. |
| Late-arriving customer | Preserve an order before its dimension arrives | Retain the fact with a governed pending/unknown key and repair later; never assign an arbitrary customer or drop it silently. |
| Degenerate invoice dimension | Keep an identifier that needs no separate descriptive entity | Store invoice number on the fact for filtering; it is not an additive measure or a high-cardinality partition. |
| Junk dimension | Govern many low-cardinality flags without exploding physical layout | Group observed flag combinations in a small dimension; do not partition by every possible combination. |
| Percentile aggregation | Calculate overall p95 across regions | Recompute from all observations or merge a compatible sketch; regional percentiles cannot be averaged. |
| Conformed fiscal calendar | Keep finance, sales and operations on one fiscal definition | Use a governed shared date dimension with documented fiscal rules; local copies drift. |
| Zero-sales coverage | Include eligible products that have no fact rows | Begin with the eligible product set and left join the aggregate, with a null-versus-zero contract. |
| Local business date | Assign UTC events to a store's local day | Convert using the store's time-zone rules at the event instant; fixed offsets fail at daylight-saving boundaries. |
| Accumulating versus transaction snapshot | Answer both lifecycle history and milestone duration questions | Keep a status-transition event fact and a one-row-per-ticket accumulating snapshot with correction rules. |
| Repeat-purchase cohort | Define 90-day cohort rate reproducibly | Specify cohort-entry event, window/time-zone boundaries, qualifying repeat and distinct denominator; exclude incomplete windows or model censoring. |
| Effective-dated hierarchy | Roll employee facts to ancestor managers as of event time | Use an effective-dated ancestor bridge with level and attribution rules; avoid counting one fact repeatedly in a total. |
| Grain migration acceptance | Preserve order counts when a source is aggregated to day/product | Document old/new grain, reconcile common-scope revenue, and retain order identity or detail for distinct counts. |
| Inventory flow and balance | Report both monthly receipts and ending on-hand | Sum receipt transactions; select the last valid product/location snapshot and keep the fact grains separate. |

## Overlap review

The checker compared every new stem against 131 legacy stems and compared pairs within the new batch. It reported no exact-stem duplication or ID collision. The highest token-similarity candidates were manually inspected: for example, a join-fan-out diagnostic versus query-layout selection, and safe line-revenue aggregation versus a query-log clustering choice, share vocabulary but ask for different decisions. Similarity scoring is a review prompt, not proof of semantic uniqueness.

No legacy stem or ID changed in this batch. Eighteen separately proposed ID-changing edits remain untouched pending an explicit decision. The remaining 470 questions in the 490-question target are not satisfied by legacy candidates; legacy items are not included in the accepted pool.

## B1 coverage and sources

- Accepted new pool: 40/490 questions overall and 40/40 for B1 modeling. If none of the legacy candidates are accepted, 450 new questions remain for the whole Professional bank.
- B1 difficulty target: 24 easy / 14 medium / 2 hard. Current: 24 / 14 / 2. Remaining: 0.
- B1 multi-select target: 6. Current: 6. Remaining: 0.
- Official sources checked: [data preparation cheat sheet](https://docs.databricks.com/aws/en/cheat-sheet/bi-serving-data-prep), [Metric View modeling](https://docs.databricks.com/aws/en/uc-semantics/metric-views/basic-modeling), [materialized views](https://docs.databricks.com/aws/en/sql/mv-st/materialized), and [liquid clustering](https://docs.databricks.com/aws/en/tables/clustering).
- Grain, additive measures, snapshot behavior, ratio weighting and allocation are general modeling rules; product documentation does not certify exam readiness.

## Verification limits

- YAML/schema, answer indices, domain, difficulty, stem-derived IDs and exact overlap checks pass; the root content validator is run separately.
- The learning path now has a modeling lesson, mini-project and `platform-checkpoint`. The chapter remains incomplete relative to its 12-lesson blueprint; other chapters still lack their final checkpoint lessons.
- No Databricks workspace or local Spark/JDK runtime was available. Static acceptance does not count as managed-runtime execution.
- No seed or deploy was run.
