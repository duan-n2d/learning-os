# B6 question semantic review
The 48-question Debug-deploy bank was compared with all 502 existing Databricks questions and internally cross-compared. This review focuses on high lexical candidates and known cross-stage objective overlaps; string similarity is a triage signal, not a semantic verdict.
## Mechanical checks
- Difficulty: {'1': 5, '2': 23, '3': 20} (easy/medium/hard = 5/23/20). Types: {'single': 40, 'multi': 8} (40 single, 8 multi).
- Correct single-answer positions: {'0': 10, '1': 10, '2': 10, '3': 10} (balanced).
- Exact normalized duplicate stems: 0; stable ID collisions: 0; new-vs-new normalized duplicate stems: 0.
- Similarity report retains 151 candidates at the configured threshold; candidates were reviewed for direct objective overlap, not automatically treated as duplicates.
## Overlaps resolved before acceptance
- B6 Q3 originally repeated the B4 committed-credential response. It now tests least-privilege scope for a CI deployment principal.
- B6 Q8 had a generic pre-deployment checklist similar in wording to other multi-select questions. It now tests blocking a destructive production resource deletion with dependency review and explicit approval.
- B6 Q18 originally overlapped B5 cross-workspace query-profile access. It now tests artifact checksum mismatch between validated build and deployment package.
- B6 Q20/Q21/Q22/Q23 originally overlapped B5 cold/warm measurement, changed-result acceptance, p95 regression, and unchanged-count/checksum reconciliation. They now test resolved environment substitution, downstream schema compatibility, skipped CI checks, and post-deploy output artifact verification.
- B6 Q28 originally covered duplicate external notifications, close to retry idempotency in Q13. It now tests incomplete files accidentally consumed by wildcard input.
- B6 Q32 originally repeated B5 overlapping effective-price rows. It now tests a reporting request whose requested query-level granularity is not present in the source.
- B6 Q17 and Q33 both once used generic ?which fields? audit wording. They now ask separately about build-to-output trace evidence and inputs needed to recalculate a charge.
- B6 Q23 was separated from B5?s unchanged-count/changed-checksum replay question; it now checks that a smoke run produced the expected output artifact, not merely a green job status.
## Limits and status
The highest-scoring remaining candidates were reviewed as different objectives: task-attempt provenance vs input-version provenance; rollback verification vs trace completeness; duplicate batch writes vs concurrency control; and deployment-boundary safeguards vs billing-scope safeguards. The remaining lower-scoring lexical candidates are preserved in the JSON receipt for later review if the pool is merged with additional domains.
The bank is source-only. No existing question IDs changed; no seed or deploy was run.
