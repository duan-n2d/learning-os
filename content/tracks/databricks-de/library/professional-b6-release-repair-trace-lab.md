---
title: "Professional B6 lab: release, repair, trace, and regression"
summary: "A controlled delivery workflow that reuses the B5 optimization project and reports the evidence from release through rollback."
category: lab
level: professional
minutes: 120
order: 23
tags: [debug-deploy, ci-cd, testing, repair, tracing, regression]
---

# Professional B6 lab: release, repair, trace, and regression

This lab carries the B5 query optimization forward into a release exercise. It separates configuration validation, deployment, execution, and data mutation. It can be completed with an isolated local fixture; that result must not be presented as a live Databricks deployment.

## Scenario and artifacts

A query rewrite from B5 reduced median runtime on a fixed snapshot. The team wants to package it for a scheduled job. The candidate release must preserve the B5 expected key set and output checksum. One task will fail after its upstream task has completed, and a repair must avoid repeating unsafe side effects.

Prepare these artifacts before testing:

| Artifact | Required fields |
|---|---|
| Release manifest | source commit, bundle/config hash, target, identity, input snapshot, rollback point |
| Test report | unit/contract/integration results, fixture version, expected checksum |
| Run trace | job/run/task attempt, timestamps, query statement ID when present, output version/checksum |
| Regression report | baseline vs candidate result equivalence, cold/warm labels, at least three trials, median/range |
| Cost report | observed usage/unit, workspace/product/time scope, price source or explicit unavailable fields |

## Part A: release gates

Use a staged workflow: inspect the change, validate bundle configuration, run static and unit checks, run contract checks against a fixed fixture, then deploy to an isolated target. A deployment command validates/applies resources; it does not prove that the workload completed or produced correct data. Keep production approval as a separate gate.

The identity used by CI should have only the permissions required to validate/deploy the intended resources. Resolve secrets at runtime from the approved secret store. Confirm that command output and failure logs do not reveal secret values. Include one negative test: an absent or invalid credential should fail without silently using a developer identity.

## Part B: test and repair a failed run

Use the same synthetic input as B5: duplicate keys, one malformed record, a late update, and a tombstone. Save the input hash and expected output digest. Run the transformation twice and verify the second run does not add duplicate effects or resurrect deleted keys.

Simulate a failure after one upstream task has completed. Record the failed task, attempt, error class, and whether output may already have committed. Choose a repair scope only after checking dependencies and output validity. If upstream inputs changed, rerun dependent work; if prior output is valid and inputs are immutable, a narrow repair may be safe. State why.

## Part C: trace the run

Join the release commit/build identifier to the deployed resource and execution identifiers. Capture job ID, run ID, task run/attempt, timestamps, input snapshot, output version/checksum, and statement ID for SQL work. Check workspace and region when reading query history; a missing query record can reflect delivery delay, access, or coverage rather than a nonexistent execution.

Avoid copying statement text or personal data into a broad report. Use identifiers and the least detail needed to support the audit trail.

## Part D: regression and cost

Re-run the B5 query under the same semantics, input snapshot, permissions, and compute configuration. Separate cold-start from warm trials. Report at least three comparable observations, median and range, output equivalence, bytes/files scanned, relevant profile operators, and any usage measure. Do not choose only the fastest run.

For cost, retain the unit and attribution scope. If a usage-to-price join cannot be read or the effective price is missing, state `cost unknown` and identify the missing evidence. Duration alone is not an exact cost measure.

## Part E: rollback

Write a rollback trigger and sequence for code/configuration and a separate recovery plan for data already committed. Test rollback on an isolated target. Verify the restored output checksum, permissions, and downstream freshness. A code rollback does not undo a prior table write.

## Acceptance checklist

- All static, unit, contract, and isolated integration checks pass.
- Repeated fixture execution preserves keys, values, and tombstones.
- The repaired output matches the B5 expected key set and checksum.
- Three or more comparable trials are recorded; cold and warm runs are labeled.
- The trace links source/release to run/task/query/output, or explicitly records missing identifiers.
- The report distinguishes observed usage from estimated cost and identifies unknowns.
- The rollback test restores the acceptance contract without claiming a data rollback that was not performed.

## When not to use this workflow

Do not deploy a bundle directly to production as a substitute for test evidence. Do not retry a non-idempotent task until you know whether its side effect committed. Do not infer live Databricks runtime performance from the local fixture. Do not report cost as zero when its usage or pricing source is unavailable.

## References

- [Databricks CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- [Troubleshoot and repair job failures](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
- [Query history system table reference](https://docs.databricks.com/aws/en/admin/system-tables/query-history)
