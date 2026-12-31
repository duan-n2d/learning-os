# Data & AI Roadmap operator gate

**Local evidence only. Hold the merge and publication.** The [publisher](../scripts/data-ai-roadmap/publish.mjs) accepts a protected D1 binding. There is no remote client, command-line write mode, Worker route, deploy job, release marker trigger or production signature here. The [PR34 rehearsal](data-ai-roadmap-local.md) remains disposable. Its key is expressly rejected by this gate.

## Fixed release

| Review item | Required value |
| --- | --- |
| [Operator manifest](../scripts/data-ai-roadmap/operator-release.json) SHA-256 | `c30ed373b347ef010e40928b568dd58842b110569bc63609f94437ef35a8d3ee` |
| PR34 source commit | `7a18cd048e9722c7311e5f22e26744586d6bcc2b` |
| Source tree | `12b6fd4e4e7e8fc3562a6dc817008cb1e0cc661a` |
| Main predecessor | `92890f9d011b9b167ae2488fa610cd47e0e2b569` |
| [Row and source inventory](../scripts/data-ai-roadmap/local-release.json) SHA-256 | `51d7f47963fcba7cf04457dc52827febfe01ff18e72b02e5e9261f6427d61efe` |
| 53-source digest | `639e31e015e6c384b2576f1e03121f31c01ac27e41b54c785481c077b1d9589e` |
| [Standalone receipt migration](../scripts/data-ai-roadmap/migrations/0030_roadmap_receipt.sql) SHA-256 | `c8deccf5e60e4eebc0587c5cd12e11c5e698dfe715036252be136326cc4ff5ac` |

The outer manifest incorporates the earlier inventory by exact byte hash. It preserves that inventory's source revision, timestamp, full row hashes and shared metadata hashes. Review the publisher commit and tree separately. A changed pin, input, target, predecessor, signer policy or mechanism requires fresh independent review.

The [database fingerprints](../scripts/data-ai-roadmap/predecessor.mjs) use SHA-256 over UTF-8 SQLite JSON in explicit order. The required predecessor is a **local expectation**. Confirm the actual published release against independent deployment records before authorizing anything.

* The ledger must contain exactly Wrangler migrations 0001–0029 in order by id. The schema after the separate receipt migration includes the ledger, tables, indexes, triggers and views. Only the engine tables `_cf_METADATA`, `sqlite_stat1` and `sqlite_stat4` are excluded. Temporary objects or disabled foreign keys stop the batch. Different DDL text can block admission even with equivalent semantics.
* The published projection covers the ten seed track records and System Design v2's 12 chapters, 81 path lessons and 80 step lessons including bodies. Creation timestamps are excluded. This fingerprint makes no assertion about other tracks' lesson banks, assessments or learner data.
* All 26 referenced concepts must match authored columns including alias serialization and source. The track, chapter, lesson, article, polymorphic link and receipt scopes must be wholly vacant or exactly complete. Reserved IDs, cross-owner rows, foreign link types and conflicting step lessons, plans, decks or questions block admission.

## Prerequisites for a separately authorized window

1. Independently verify the exact publisher commit/tree, dependency lock, source tree, reviewed row inventory, hashes, migration and tests. Rehearse with Node 24, Git, tar, full local Git objects and locked dependencies. Run `npm run test:roadmap`, `npm run validate` and `npm run typecheck`. Keep CI read-only. The tests use ephemeral keys and synthetic operator evidence. No CI output grants approval.
2. Have an independent reviewer sign the **exact manifest bytes** including the final LF using a dedicated externally held Ed25519 key. Keep private material in the external signer. Authenticate its public SPKI DER SHA-256 fingerprint over a separate reviewed channel. Record owner, validity, revocation status, approval window and signed digest in protected change records. Pin the fingerprint in the protected runner. Do not accept trust configuration from the release bundle, operator request or PR. Retain the public key and signature for reconciliation. A revoked or missing trust anchor requires a new review.
3. A separate operator must verify control of the exact production account and database against the approved infrastructure inventory. Use an isolated, access-controlled, single-use runner with one primary D1 binding `DB` for `learning_os`. Attest its actual account ID and database UUID from independent provisioning evidence. Hash each literal UTF-8 identifier without a newline and compare both with the manifest. D1 SQL cannot attest binding identity. Never echo the manifest as proof of target. Abort if the host cannot guarantee this mapping, primary reads, atomic D1 batches or exclusive operator access. No such live runner is connected here.
4. Freeze competing content/schema writers, bulk jobs and deploys. Retain the snapshot-aware 0029-compatible Worker rollback floor. Verify the predecessor release, migration ledger, schema, shared concepts and vacant namespace from scoped evidence. Review any discrepancy separately, including an unexpected existing receipt. No full seed, path-triggered action or source-only merge. Main push can still migrate and deploy through the existing repository workflow. Plan that independently and exclude every seed option.
5. Create and validate the backup below. Check account-wide Free consumption, competing traffic, storage and reservation before migration and each invocation. Under separate operator authorization apply **only** the verified standalone receipt DDL once, after 0029. It lives outside the automatic migration directory. Leave the 29-entry Wrangler ledger unchanged. On ambiguous DDL acknowledgment inspect the actual table and schema before proceeding. Never drop or recreate an existing receipt table to force a match.

## Protected invocation contract

The trusted host constructs `createPublisher({ DB, target, reviewerSha256 })` once. The attested descriptor has exactly `binding`, `database_name`, `account_id_sha256` and `database_id_sha256`. Keep that capability private. Fail closed if an authorized binding host is unavailable. Do not expose a client-selected D1 handle, unconstrained SQL proxy or HTTP endpoint.

Call the returned function with two separate arguments.

* The operator supplies `{ action, reviewedSha256, revision, backupSha256, headroom }`. Enter the independently recorded digest, PR34 commit and validated backup evidence digest. Never derive approval from the candidate during invocation.
* The reviewed bundle supplies `{ manifest, signature, publicKeyDer, inventory }`. Use the raw manifest Buffer, canonical base64 detached signature, public SPKI DER bytes and the result of `readInventory()` from [release.mjs](../scripts/data-ai-roadmap/release.mjs) in a clean reviewed checkout. The compiler verifies the inventory, exact file bytes and every resulting row. No SQL or table names come from operator input.

Headroom is a fresh operator attestation from account-wide evidence, after reserving other traffic. Supply integer `checkedAt` in epoch milliseconds from the same UTC day within five minutes, `remainingReads` ≥ 500,000, `remainingWrites` ≥ 10,000, and both `databaseFreeBytes` and `accountFreeBytes` ≥ 16,000,000. These conservative release thresholds cover the release, verification and contingency. Confirm actual limits, per-query sizes, runner CPU and usage before proceeding. SQL cannot reserve account quota. Stop on stale evidence, unexpected usage, capacity pressure or reset.

| Operation | Statements | Local rows read | Local rows written | Logical changes |
| --- | ---: | ---: | ---: | ---: |
| Install | 43 | 29,458 | 583 | 154 |
| Verified replay | 13 | 13,176 | 0 | 0 |

These are disposable D1 measurements, excluding setup, DDL, backup and independent validation. Each invocation caps statements at 45 against a 50-statement Free budget, with one or zero binds per statement. Scan bounds run before comparisons. Preflight above 50,000 reads stops publication. An unexpected final count or usage above 150,000 reads or 1,000 writes requires reconciliation since commit may already have occurred. Index writes count toward usage.

## Backup, rollout and recovery

1. Keep an access-controlled, checksummed preimage of the target identity, migration and schema definitions, published projection, 26 dependencies, vacant scoped keys and receipt state. Archive the reviewed artifact, signature and public verification material separately. Include the intended DDL and before/after schema fingerprints. Verify by restoring the scoped evidence against an isolated predecessor and comparing hashes, foreign keys, expected deltas and replay. Record the SHA-256 of the validated backup record as `backupSha256`. The gate binds this digest into the receipt. The operator is responsible for validating the external backup itself.
2. Run `inspect` on primary after the DDL. Only `vacant` permits a first install. Obtain final operator admission for `install` on that exact evidence. One 30-statement write batch repeats the guards, issues six plain inserts and verifies every projection and invariant before commit. Expect one track, seven chapters, 21 lessons, 22 articles, 102 links and one receipt. No progress or history queries are needed.
3. Record the response, usage, signed manifest, signer fingerprint, backup digest, operator and time externally. Repeat `inspect` with identical evidence and fresh headroom. Require `replay`, the same durable receipt and zero changes. Verify scoped readback and application navigation, lesson resources, articles and concept links without generating learner activity. Archive the scoped after-image with its receipt. Release the freeze only after verification.
4. On failure, race, timeout or lost acknowledgment, stop writes and reconcile with `inspect` on primary. A complete matching receipt **and** matching payloads mean success. A verified vacant predecessor allows a separately admitted retry from the archived signed bundle. This is also the bounded restore path on a verified empty scope. Rehearse on an isolated copy first. Never clear rows or a receipt to simulate vacancy.
5. Any partial state, missing receipt with content, different release, unexpected schema or changed dependency blocks this publisher. Isolate the issue, compare the scoped backups and receipts offline, and review a separate additive roll-forward retaining stable IDs and all learner history. If needed, hide discovery through a separately reviewed compatible application change. Never delete a track or cascade into progress, rewind the global database by default, run a broad seed, or reset shared metadata. Leave the additive table in place even after an aborted release.
