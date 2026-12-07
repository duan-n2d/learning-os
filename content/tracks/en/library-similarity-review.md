# EN library similarity review

Reviewed all 11 pairs at or above cosine 0.12 in the refreshed 51-article source
snapshot at `practice/runtime-evidence/2026-12-06-followup-current/library-similarity.json`.
Also retained the earlier candidate `b2-proposal-project-lab` ↔
`b2-sentence-choice-lab` in the review; its refreshed score is below 0.12. The
scan found zero identical normalized paragraphs of at least 160 characters.
Similarity is a triage signal, not a proof of duplication; decisions below compare
the learning outcome, task, evidence, and expected learner output.

| Pair | Review and decision |
|---|---|
| `b2-evidence-and-paragraph-lab` ↔ `b2-proposal-project-lab` | Keep both as a sequence. The first reads an update, checks claims against evidence, and prepares a claim–evidence table. The second uses that table to write and revise a 120–150 word proposal with a rubric. The first does not substitute for the writing deliverable. |
| `b4-task2-outweigh` ↔ `b4-task2-outweigh-editing-practice` | Keep both. The first teaches the comparison rule and analyzes the prompt; the second diagnoses flawed reasoning, checks evidence scope, and produces a portfolio draft. Same prompt is intentional reuse for guided practice. |
| `b4-task1-line` ↔ `b4-task1-line-model-and-practice` | Keep both as a sequence. The first reads the supplied graph and groups data; the second adds a full-length model, translation, inference checks, and a separate scored practice. It reuses the same dataset so learners can verify their report. |
| `task2-descriptors-and-revision` ↔ `writing-task2-structure` | Keep both with distinct jobs. `writing-task2-structure` is the overview: task format, timing, prompt types, and a sample outline. `task2-descriptors-and-revision` applies the four public criteria to diagnose and prioritize revisions, with Vietnamese-learner error examples. Criterion names recur by design; the article bodies are not interchangeable. |
| `b1-email-writing-and-editing-project` ↔ `b1-learning-and-editing-lab` | Keep both as a sequence. The lab reads the notice, extracts facts, and learns contextual vocabulary; the project drafts an email, corrects errors, and asks about information the notice omits. Different input evidence and learner output. |
| `b4-task1-bar` ↔ `b4-task1-line` | Keep both. They use different chart forms, datasets, and reading skills: categorical comparison/ranking versus trends at stated time points. The line article reuses its own overview dataset intentionally. |
| `b4-task1-bar` ↔ `b4-task1-pie` | Keep both. The bar chart tests comparison across transport modes; the pie charts test composition, denominator, and the distinction between share and absolute count. |
| `b3-argument-and-evidence-lab` ↔ `b3-argument-claim-and-model` | Keep both as a sequence. The first compares source paragraphs and limits claims to evidence; the second revises an overclaim and constructs a bounded argument using mechanism, example, and limitation. |
| `b4-task1-line` ↔ `b4-task1-pie` | Keep both. Different visual encodings and reasoning: trend over time in three series versus category shares whose totals are normalized to 100%. |
| `b4-task1-line` ↔ `b4-task1-map` | Keep both. A line graph requires selecting and comparing numeric trends; a map requires describing spatial changes, orientation, replacement, and unchanged features. |
| `b4-task1-line` ↔ `b4-task1-table` | Keep both. The line graph practices trends and changes at stated years; the table practices category comparisons across before/after states, totals, units, and a zero baseline. |
| `b2-proposal-project-lab` ↔ `b2-sentence-choice-lab` | Keep both. The sentence lab selects relative clauses, passives, conditionals, word families, and phrasal verbs to preserve meaning. The project applies learned structures in a complete evidence-based proposal and self-assessment. Shared prompt context is deliberate scaffolding. |

## Disposition

No pair is a duplicate that should be deleted or merged. The related articles are
sequenced practice or use different chart types, writing outputs, or evaluation
skills. Preserve their links and learner-facing IDs. Re-run the scan after edits;
the refreshed evidence must carry hashes of the corrected source.
