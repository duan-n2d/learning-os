# B3 question bank: duplicate and scope review

## Scope

The B3 bank contains 109 new questions: 58 `code-processing` and 51 `manipulation`. The review script compares normalized stems and generated stem IDs against all 211 questions in the existing Databricks question files. It also reports lexical similarity as a triage aid. The current receipt is `practice/runtime-evidence/b3-question-review.json`.

## Automated results

- Exact or normalized duplicate stems within B3 and against the existing bank: **0**.
- Stem ID collisions against the existing bank: **0**.
- Lexical candidate pairs at the configured thresholds: **295**. This is a signal count, not a duplicate count.
- Difficulty and question-type quotas match the B3 blueprint exactly; single-answer options are balanced across positions.

## Reviewed high-similarity signals

The closest signals were checked for what the learner must decide, not just shared vocabulary:

| Candidate | Decision | Why they remain distinct |
|---|---|---|
| `manipulation-b3` #25 vs #35 | Keep both | `LAG` retrieves the preceding row; `LEAD` retrieves the following row. They are intentional inverse operations with different requested output. |
| `manipulation-b3` #4 vs #25 | Keep both | A rolling frame defines a multi-row aggregate; `LAG` retrieves a value from one earlier row. |
| `manipulation-b3` #2 vs #34 | Keep both | `UNION ALL` preserves occurrences from either input; `INTERSECT ALL` keeps shared occurrences with multiplicity. The stems describe different set semantics. |
| `code-processing-b3` #37 vs `ingestion-b2` #26 | Keep both | B3 checks invariants of a replayed CDF current-state projection; B2 checks batch-level input lineage and reconciliation metadata. |
| `manipulation-b3` #21 vs #43 | Keep both | One retrieves a value by map key; the other counts map entries. |
| `manipulation-b3` #37 vs #48 | Keep both | One defines a key-wise map merge with missing-key behavior; the other guards positional set-operation alignment. |
| `manipulation-b3` #26 vs #28 | Keep both | One specifies the interpretation of an approximate metric; the other validates compatible query inputs before a set comparison. |
| `code-processing-b3` #44 vs `ingestion-b2` #40 | Keep both | The B3 item tests the pandas UDF Series-to-Series contract; B2 asks about retry-safe effects in `foreachBatch`. |

Other high lexical scores use shared scenario words such as “team”, “pipeline”, “evidence”, “contract”, and “which safeguards”. The checker records up to the top 100 candidates for follow-up. The table above records representative high-similarity decisions and does not claim that every lexical candidate has had a human semantic verdict.

## Limits and acceptance

Text similarity cannot establish semantic uniqueness. This review catches exact/normalized duplicates and records a focused semantic check of the closest operation-level overlaps; it does not prove that every question in a 320-question bank is pedagogically unique. The B3 questions have not been run in a managed Databricks workspace. Local SQLite tests validate only the explicitly modeled fixture behavior, not Spark, Delta, Auto CDC, Structured Streaming, or Databricks runtime semantics.

Source remains unseeded and undeployed. The 18 previously identified legacy stem migrations and one duplicate `Repair run` card retirement remain separate unresolved decisions; this B3 review does not silently change legacy IDs or retire cards.
