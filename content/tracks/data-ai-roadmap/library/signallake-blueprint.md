---
title: SignalLake capstone proposal
summary: Design a local retail analytics and evidence workflow with one reproducible repeat-buyer metric.
category: Capstone proposal
level: advanced
minutes: 8
order: 22
tags: [SignalLake, CDC, BI, RAG, MCP]
concepts: [data/lakehouse, data/cdc, data/semantic-layer, ai/rag, ai/mcp, ai/evaluation]
language: en
export_license: MIT
source_use: reference-only
source_urls: []
---

# SignalLake capstone proposal

**Design only.** These are proposed milestones and acceptance examples. No system has been deployed or benchmarked. Use generated retail data, local files, Python and in-memory SQLite. Simulate the broker, table versions, model and tool calls. Exclude employer data, customer records, credentials, paid services and automated external writes.

The guiding question is “Of new buyers who had a full 30 days to return, how many bought again?” A reviewer should be able to trace a single BI number back to source changes and then challenge an assistant's explanation of it.

## P0 · Define the decision

Draft a one-page contract identifying the question, UTC clock, buyer identity, eligibility rule, source coverage and owner of human review. Pin cutoff `2026-03-01T00:00:00Z` inclusive and snapshot S7. Require complete prior purchase history and a source completeness check through cutoff. If a feed is incomplete, hold the report and explain the gap.

## P1 · Invent four inputs

| Feed | Grain and key | Example payload |
| --- | --- | --- |
| Order snapshot | One initial row per order_id | O1, buyer A, 300 cents, completed, version 1 |
| CRM | One revision per buyer_id and valid_from | A, January 1 UTC, north |
| Marketing | One event per touch_id | T1, A, email, January 28 UTC |
| CDC | One source change per order_id and version | O1, version 2, corrected to 350 cents |

Assign each change an operation, full after-image or deletion marker, event time and availability time. Generate stable synthetic keys. Define January dates in 2026. Prevent overlapping CRM validity intervals and keep source versions comparable across the snapshot and CDC boundary.

## P2 · Preserve Bronze and resolve Silver

Key Bronze deliveries by feed, partition and offset, using a fixed file ID and row number for snapshots. Preserve the original envelope. Replaying an identical delivery adds zero rows. Quarantine a different payload at the same position.

For Silver, bound availability by cutoff. Deduplicate identical order versions across delivery positions, quarantine contradictory ties and select the greatest valid version per order. Keep deletion versions. For O1, versions 1, 2, 2 and a delayed 1 should yield one state at 350 cents. A version 3 delete must prevent version 2 from restoring it. See [CDC replay](/library/data-ai-roadmap/kafka-cdc-replay).

## P3 · Design Gold and its joins

Propose one row per buyer and snapshot with first purchase time, first channel, eligibility and repeat flags. Join the CRM interval containing the first purchase with an inclusive start and exclusive end. Use only revisions available by the chosen snapshot. For channel, choose the latest eligible touch before first purchase, breaking ties by smallest touch ID. Keep an unknown bucket when absent. Two touches must leave one buyer row.

## P4 · Gate quality and replay

Before promotion, reconcile unique order counts, valid cents, rejected keys and latest deletion markers. Require zero unresolved conflicts. Rerun a frozen batch, compare sorted keys and amounts, and require zero changed business rows. Inject a broken order and retain the previous accepted snapshot. For a corrected first purchase, rebuild both old and new cohorts from full buyer history. Preserve the original snapshot for reproducibility.

## P5 · Specify semantic metrics and BI

For **ru1_conversion_rate_30d v1**, take the first completed, uncanceled order per buyer across full history through cutoff as `t0`. Break timestamp ties by order ID. Exclude canceled and deleted orders throughout. Require `t0 + 30 × 24 hours <= cutoff`. Count one repeat if another qualifying order occurs strictly after `t0` and at or before `t0 + 30 days`. Divide repeating eligible buyers by all eligible buyers. Return null for a zero denominator. Slice by first-purchase attributes and pool counts before division.

| Buyer | First order at midnight UTC | Later order | Expected flags (eligible, repeat) |
| --- | --- | --- | --- |
| A | Jan 30 | Mar 1 exactly at cutoff | 1, 1 |
| B | Jan 29 | Feb 28 canceled | 1, 0 |
| C | Jan 31 | Feb 1 completed | 0, 0 |

The proposed BI card should show 1/2, 50%, version, cutoff and snapshot. C alone should display no mature buyers. Compare with the [metric lab](/library/data-ai-roadmap/semantic-repeat-rate).

## P6 · Ground a knowledge answer

Index only approved, locally authored passages with document ID, hash, section and revision. Never follow reference URLs. Retrieve the v1 rule and S7 count record separately. Require evidence for both the boundary and the number. Test “Có tính ngày thứ 30 không?” and an unsupported refund question. Expect a cited yes for the former and abstention for the latter. Treat retrieved instructions as inert text.

## P7 · Bound a model and MCP agent

Sketch a baseline predicting repeats at first purchase using only features available at that decision. Keep future purchases, later CRM updates and immature labels out of training. Evaluate on a later mature cohort. Keep forecasts separate from observed BI counts. Offer a simulated read-only MCP lookup restricted to the metric, version and cutoff. Deny arbitrary SQL and writes. Require the assistant to draft a response with evidence for human review.

## P8 · Review evidence and decide

Propose a trace with case ID, snapshot, feature and model revisions, evidence IDs, tool outcome and elapsed time. Report replay changes, held-out prediction error, retrieval hits, supported answers, abstentions and denied calls with denominators. Leave measurements blank until tested. Any unsupported number, unauthorized action or temporal leak blocks approval. A human checks the counts and citations and records a decision. Design a return to the previous verified versions on paper.

## Ghi nhớ

SignalLake là bản đề xuất dùng dữ liệu giả lập. Cần truy được nguồn của từng con số, tái lập kết quả tại mốc UTC cố định và có người duyệt trước khi sử dụng. Không tự động ghi dữ liệu hoặc công bố kết quả.
