# Kafka question bank semantic review - 2026-12-07

## Scope and result

Reviewed all 72 current source questions: 12 original broad questions plus 60 additions across six path domains. The six new banks each contain 10 questions with difficulty 4 easy / 4 medium / 2 hard, nine single-choice and one multi-select. Single-choice answer positions vary across all four options.

Exact normalized-stem check: 0 duplicate stems. All 12 original question IDs remain present; 60 new IDs are additive. An automated similarity screen is a triage signal only; it does not prove semantic uniqueness.

## Manual overlap decisions

| Existing broad objective | New related items | Decision |
|---|---|---|
| Same-key ordering (foundations Q1) | fundamentals Q2 explicit partition override; Q10 partition expansion | Distinct operational conditions: explicit routing and changed hash mapping are not alternate wordings of choosing a key. |
| Consumer assignment (foundations Q2) | No new question asks the same consumer-count scenario | Kept the original as the single introductory assignment question. |
| Effect before offset commit (foundations Q3) | fundamentals Q3 offset gaps; reliability Q2 contiguous completion; ingestion Q6 sink/file retry | Related delivery family, distinct tasks: read position gaps, safe prefix commit for async work, and connector sink commit boundary. Reviewers must not count these as three phrasings of “could replay.” |
| Compaction (foundations Q4) | fundamentals Q5 tombstone cleanup/retention | Retained as a narrower delete/tombstone lifecycle decision; the broad question checks compaction purpose. |
| Debezium WAL (foundations Q5) | ingestion Q1 prerequisites; Q2 snapshot; Q3 slot lag; Q9 snapshot/log handoff | Distinct setup and recovery operations, not another “why WAL vs polling” item. |
| Avro backward default (foundations Q6) | contracts Q1 nullable union; Q2 subject scope; Q3 schema ID; Q5 policy scope; Q6 transitivity; Q7 rename/alias; Q9 quarantine | Distinct schema authoring, policy, wire-format, and incident tasks. None asks the original broad backward/default question again. |
| Event time/watermark (foundations Q7) | processing state store, session window, join state, checkpoint and repartition items | Distinct engine state, recovery and key-locality tasks. The new bank does not ask the original “which concept handles late events?” question again. |
| Lag/throughput/skew (foundations Q8) | operations rebalance triage, under-replication, hot key, capacity, access, TLS, quota, partition cost and alert design | Distinct observable diagnosis/configuration decisions; Q9 alert design is related to monitoring but tests threshold/scope/duration rather than choosing metrics. |
| DLQ metadata (foundations Q9) | reliability Q1 poison-record policy; Q4 duplicate DLQ window | Distinct failure policy and side-effect boundary; metadata retention/secret protection remains in the original. |
| Kafka transaction vs external API (foundations Q10) | reliability Q8 transactionally publishing Kafka output and input offsets | Kept as a boundary contrast: the new item is internal Kafka consume-transform-produce, while the original asks why an external API is outside that transaction. |

## Domain review ledger

- **fundamentals:** KRaft quorum, explicit partition routing, offset gaps, retention/archive, tombstones, minimum ISR, controller role, rack placement, read-committed LSO, and partition-count migration.
- **ingestion:** PostgreSQL replication setup, snapshot read, WAL retention, deletes, Connect workers/tasks, sink retry boundary, file finalization, source versioning, snapshot handoff, and field-level reconciliation.
- **contracts:** nullable union, subject naming/scope, wire schema ID, decimal semantics, transitive policy, rename/alias, quarantine metadata, and vocabulary migration.
- **processing:** state changelog, stateless work, session windows, checkpoint storage, join-state cleanup, checkpoint compatibility, output mode, repartitioning, reproducibility evidence, and engine selection.
- **reliability:** poison records, contiguous offset completion, stable idempotency keys, DLQ replay window, producer idempotence scope, rebalance handling, stale CDC versions, Kafka transactions, worker-pool commits, and delete resurrection.
- **operations:** repeated rebalances, under-replication, key skew, capacity forecast, ACL, SASL/TLS roles, quotas, partition overhead, alert quality, and source-to-sink incident triage.

The related pairs above are intentionally progressive and assess different decisions. If a future reviewer finds that a checkpoint only tests the introductory answer, split or replace that item before adding more question variants.

## Stable-ID and runtime boundary

practice/runtime-evidence/domain-filter-check.json exercises the actual createExam worker function with current YAML and an in-memory adapter. It verifies each path domain selects 10 in-domain questions, each bank has the target difficulty/answer-position mix, original IDs remain, exact normalized stems are unique, and no real D1 write occurs. It is not a browser or live D1 test. The single-node Kafka/Avro runtime receipts cover only their declared fixtures; Connect, Registry service policy, multi-broker HA, and cloud sink remain unverified.
