---
title: "Professional B5 lab: monitoring, query evidence, and cost attribution"
summary: "A reproducible workflow for pipeline signals, query evidence, performance trials, and usage attribution."
category: lab
level: professional
minutes: 90
order: 22
tags: [monitoring, optimization, query-profile, cost, reconciliation]
---

# Professional B5 lab: monitoring, query evidence, and cost attribution

This lab extends the synthetic B3 pipeline and B4 access fixture. It teaches a repeatable investigation workflow: define an observable contract, reconcile data, inspect query evidence, compare a controlled optimization, and report usage with its limits. The local fixtures are useful for correctness and workflow practice; they do not prove managed Databricks performance or billing behavior.

## Scenario and inputs

A daily customer-events pipeline is expected to produce 1,000 rows by 06:00 UTC. The source has two late files, ten invalid records, five duplicate business keys, and one replayed batch. A governed target contains the current customer state. An analyst also runs a query that became slower after its filter pattern changed.

Use synthetic records only. Record the input version/hash, expected key set, batch ID, run ID, and relevant query text hash before changing anything. Keep access tests on the same identity and workspace used by the workload.

## Part A: define signals with denominators

Keep the measures separate:

| Signal | Example formula | What it answers |
|---|---|---|
| Freshness | latest successful event time compared with 06:00 UTC SLA | Did usable data arrive on time? |
| Completeness | arrived expected partitions / expected partitions | How much expected input arrived? |
| Validity | invalid rows / rows evaluated | How many evaluated records violate the contract? |
| Duplicate rate | duplicate business keys / input records | How much repeated input appeared? |
| Reconciliation | accepted + rejected + duplicate + excluded compared with raw input | Can every input row be accounted for? |

For example, 198 of 200 expected partitions is 99% arrival coverage. Ten invalid rows out of 1,000 evaluated rows is a 1% invalid rate. If no rows were evaluated, the validity rate is unknown; it is not 0%.

An alert should include the metric, numerator/denominator, window, severity, owner, notification route, deduplication key, and recovery rule. A single late partition can create a warning; two consecutive missed SLA windows may page the owner. Missing telemetry should create a separate “metric unavailable” signal.

## Part B: reconcile before tuning

For each batch calculate:

```text
raw_input = accepted + rejected + duplicate + intentionally_excluded
expected_target_keys = actual_target_keys
```

Check both totals and key-level differences. A matching count can hide one missing customer replaced by one unexpected customer. Replay the same batch and verify that the logical target count, key set, and latest version stay unchanged. Test a late update and a tombstone separately.

Save a reconciliation table with one row per batch and fields for input version, raw count, accepted, rejected, duplicate, excluded, output count, missing keys, unexpected keys, run ID, and status. Keep quarantine rows separate from intentionally excluded records.

## Part C: connect a run to query evidence

In a managed workspace, begin with the job or pipeline run and its task attempts. For a SQL warehouse or supported serverless workload, use Query History to find the statement and open its query profile. Record the statement ID and workspace so another reviewer can open the same profile. Query history availability and access can depend on workspace, region, permissions, and feature setup; if it is unavailable, use the UI or job logs and record the gap.

The profile can expose operators and runtime evidence such as rows processed, time, and memory. Use it to form a testable hypothesis. For example: “The fact-to-dimension join is the largest observed stage and exchanges many more rows than it returns; a filtered broadcast candidate may reduce shuffle if the build side fits memory.” Then check cardinality, semantics, and memory limits before changing the query.

Do not infer a bottleneck from total wall time alone. Separate queue/startup time, scan, join, aggregation, spill/shuffle, and result transfer where the environment exposes them.

## Part D: attribute usage and state limits

Where permissions allow, `system.billing.usage` records billable usage and associated resource, identity, product, and custom-tag metadata. Start with a bounded time interval and retain the usage unit. To estimate list-price cost, join the usage record to the matching SKU price effective at that time; list price is not necessarily the account's final billed amount.

Illustrative query skeleton:

```sql
SELECT
  workspace_id,
  billing_origin_product,
  usage_unit,
  SUM(usage_quantity) AS quantity,
  COUNT(*) AS usage_records
FROM system.billing.usage
WHERE usage_date >= DATE '2026-01-01'
  AND usage_date <  DATE '2026-01-02'
GROUP BY workspace_id, billing_origin_product, usage_unit;
```

Confirm column names and the interval supported by the target table version before running. If metadata or permission is unavailable, write “unattributed / not observable” rather than zero. Custom tags must exist when usage occurs to attribute that usage later.

## Part E: controlled optimization experiment

Freeze the input snapshot, query semantics, identity, permissions, compute class, and configuration. Run a baseline at least three times; keep cold-start and warm results separate. Change one thing, such as a join strategy or data layout, then run at least three more times under the same conditions.

Compare median and range, rows/keys/checksum, bytes or files scanned, relevant query-profile evidence, and usage. Do not call an optimization successful if output differs, permission behavior changes, or the measured sample is too small. A no-op or slower result can pass if the hypothesis is falsified and the report explains why.

## Acceptance rubric

Submit the source version, reconciliation equation and key diff, alert rules, run-to-statement evidence, baseline/changed trial table, output equivalence check, usage unit/source, and known telemetry limits. Score six items from 0–2: reproducibility, correct oracle, negative/replay coverage, evidence links, honest cost/permission limits, and decision quality. Pass at 10/12 with no correctness failure. If the environment lacks managed Databricks, use the local fixture and mark query-profile, billing, and runtime checks **not run**.

## Official references

- [Query profile](https://docs.databricks.com/aws/en/sql/user/queries/query-profile)
- [Query history system table](https://docs.databricks.com/aws/en/admin/system-tables/query-history)
- [Monitor costs using system tables](https://docs.databricks.com/aws/en/admin/usage/system-tables)
- [Billable usage system table reference](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- [Query performance insights](https://docs.databricks.com/aws/en/sql/user/queries/performance-insights)
- [Optimize join performance](https://docs.databricks.com/aws/en/transform/optimize-joins)

## When not to use this approach

Do not tune before capturing a comparable baseline, or estimate dollars from duration when usage and price evidence are absent. If the run is too small to show a measurable effect, report that limitation instead of a speculative win.
