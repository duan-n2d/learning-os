# Data-eng library similarity review — 2026-12-06

Reviewed the five pairs at or above the scanner threshold (cosine ≥ 0.12) in
`practice/runtime-evidence/library-similarity-2026-12-06.json`. Cosine is a
candidate-finding heuristic, not a duplication verdict. I compared article purpose,
section structure, examples, and practice task. No pair has the same instructional
outcome; the overlapping vocabulary reflects prerequisites or adjacent scope.

| Pair | Similarity | Decision and distinct learner outcome |
|---|---:|---|
| `data-modeling` / `foundations` | 0.1792 | Keep both. `foundations` orients the learner to modeling traditions in the full data-engineering lifecycle. `data-modeling` teaches grain, fact/dimension, SCD, join safety, normalization, and a repeatable modeling lab. The latter is the focused reference and practice piece. |
| `infrastructure` / `storage-warehousing-and-formats` | 0.1493 | Keep both. `infrastructure` compares workload fit and platform architecture, including DuckDB/Arrow/DataFusion, serving, capacity, and operational ownership. `storage-warehousing-and-formats` drills into file/table formats, transaction boundaries, snapshots, recovery, and physical layout. Shared warehouse/lake vocabulary is needed to frame the deeper storage lesson. |
| `b1-window-and-query-plan-lab` / `window-functions` | 0.1418 | Keep both. `window-functions` is the concept guide for frames, ranking, running totals, `LAG`/`LEAD`, and deterministic ordering. The B1 lab applies tie-break rules to a fixed fixture and asks the learner to inspect a bounded query plan. It has a separate runnable acceptance output. |
| `phase-3-ai-native-workflows` / `project-4-llm-extraction-pipeline` | 0.1300 | Keep both. The phase article is an eight-week sequence with outcomes, safety gates, linked lessons, and handoff expectations. Project 4 is the implementation specification for one extraction pipeline, its schema, review/correction path, and measurable acceptance criteria. The phase links the project as an example rather than duplicating its instructions. |
| `evaluation-and-observability` / `rag-pipeline` | 0.1208 | Keep both. The evaluation article covers task-specific metrics, release regression, trace redaction, and production monitoring across AI workflows. `rag-pipeline` focuses on retrieval stages, chunking, evidence/citations, retrieval-specific measurements, and its small local fixture. The shared evaluation terms are prerequisite links; the mechanisms and test targets differ. |

The scanner found **0 repeated normalized paragraphs of 160+ characters** after
the eight article-specific B5 bridge rewrites. The `lifecycle-and-practice` overlap
with `professional-development` was a genuine scope collision: both compared job
roles and portfolio evidence. The lifecycle article now uses a concrete late-source
incident, safe replay/reconciliation steps, and a handoff-ready runbook exercise;
the professional-development article retains career evidence, learning resources,
and portfolio guidance. Transfer that source edit as recorded in `upstream-fixes.md`.

This is a manual content-scope review, not proof that no short or implicit repetition
exists anywhere in the track. Remaining candidate pairs are retained because each
has a separate chapter outcome, example, or assessed artifact.
