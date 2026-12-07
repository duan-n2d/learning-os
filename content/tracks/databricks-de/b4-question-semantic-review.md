# B4 question bank review

Review scope: 81 newly authored questions in `governance-b4.yaml` and `security-compliance-b4.yaml`, compared against all 320 pre-B4 Databricks questions and within the B4 bank. The checker uses normalized exact stems, stable question IDs, and `SequenceMatcher` as a candidate finder. Similarity is a triage signal, not a semantic-duplicate verdict.

## Structural result

- Governance: 39 questions; difficulty 6 easy / 21 medium / 12 hard; 33 single-answer and 6 multi-answer.
- Security and compliance: 42 questions; difficulty 8 easy / 19 medium / 15 hard; 34 single-answer and 8 multi-answer.
- Total: 81 questions, 14 multi-answer questions, balanced correct-answer positions for single-answer questions.
- Exact normalized duplicate stems: 0. Stable ID collisions with the existing bank: 0.
- Compared against all 320 existing Databricks questions. The checker found 115 lexical candidates, all stored in the receipt for review.

## Within-B4 candidate decisions

The 14 highest-scoring within-B4 pairs were reviewed by the decision each asks a learner to make:

| Pair | Distinct decisions | Outcome |
|---|---|---|
| Security 10 / 15 | End-to-end erasure and downstream copies / one-record legal-hold exception | Keep both |
| Governance 5 / 15 | Schema grant scope and blast radius / ABAC migration parity | Keep both |
| Security 11 / 38 | Volume file-read privilege / read-only workspace binding blocks a write | Keep both |
| Governance 10 / Security 39 | ABAC tag/policy change plan / workload run-as identity cutover | Keep both |
| Governance 5 / Security 39 | Broad reader grant review / workload identity cutover | Keep both |
| Governance 5 / 20 | SELECT grant scope / DENY policy rollout safeguards | Keep both |
| Security 3 / 12 | Required volume read privilege / least-privilege storage-path design | Keep both |
| Security 10 / 39 | Erasure data-flow closure / run-as identity cutover | Keep both |
| Governance 20 / Security 5 | DENY rollout / separate table and volume authorization layers | Keep both |
| Security 3 / 5 | Volume read privilege / diagnose independent table and file-path permissions | Keep both |
| Governance 1 / 7 | MANAGE without SELECT / diagnose row filtering versus column masking | Keep both |
| Governance 1 / 3 | MANAGE without SELECT / validate tag-targeted column masking | Keep both |
| Governance 10 / 15 | Pre-deployment tag/policy controls / migration from table exception to shared ABAC | Keep both |
| Security 20 / 39 | Provider-share evidence and recipient copies / run-as identity cutover | Keep both |

One additional Governance overlap was found outside that list: two questions both asked for general evidence of an ABAC tag/policy change. The second was rewritten as a post-deployment root-cause scenario for an unexpected mask match. The updated bank checker was rerun; the revised question tests tag-assignment history and active policy scope rather than the first question's pre-deployment change controls.

That authored B4 draft's stem-derived ID changed before the question was seeded: `s_6e54344ac76016fe` → `s_517c11abd8569445`. This was a new, unseeded B4 question with no learner history; the checker confirms it does not collide with any of the 320 existing Databricks question IDs.

## Cross-bank candidate review

The 101 candidates against the prior bank share generic language such as "review", "controls", or "evidence", but test distinct outcomes. Examples include Unity Catalog grants versus SQL operators, Auto Loader tuning, CDF current-state rules, model metrics, or Delta UniForm behavior. Erasure, masking, workspace binding, ABAC, volume access, and incident-response questions are assessed against the relevant prior questions in the receipt; none repeats the same tested decision and rationale. One early open-sharing-provider proposal did repeat a pre-existing governance objective and was replaced with a scenario about containing a leaked recipient credential.

This is a focused editorial review, not a formal proof that no semantic overlap exists. Exact normalized duplicate stems and stable ID collisions are both zero. The candidate receipt retains all 115 pairs for future review.

## Evidence and limits

Receipt: `practice/runtime-evidence/b4-question-review.json`. Checker: `practice/check_b4_question_bank.py`. The bank has not been seeded. This review does not establish managed Databricks runtime behavior or exam certification readiness.
