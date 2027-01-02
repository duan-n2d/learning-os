# Data & AI Roadmap operator gate

## Chosen publish route

The signed gate described below was never connected to production. This app has one owner, so the roadmap is published the way System Design was, with a scoped seed.

1. Merge to `main`. This deploys the Worker and does **not** publish the roadmap. A full remote seed skips it too.
2. Run **Check and deploy** on `main` with only `seed_roadmap` ticked. It prints a D1 Time Travel bookmark, adds the track, and prints the row counts: 7 chapters, 21 lessons, 22 articles.
3. Open a lesson and an article in the app.

[The scope test](../tests/roadmap-seed-scope.py) runs in CI on existing content and learner rows. It checks that publishing adds 153 rows, changes none, and writes nothing when repeated. Later edits to the roadmap use the same input and update rows in place.

To undo, run `npx wrangler d1 time-travel restore learning_os --bookmark=<bookmark>` within 7 days (Free plan). It rewinds the **whole** database, including anything studied since, so use it soon after a bad publish.

This route has no independent signature or target attestation. It relies on access to the GitHub repository and its Cloudflare token.

## Signed gate (reference, not in use)

**Local evidence only. Do not connect this gate to production as is.** The [publisher](../scripts/data-ai-roadmap/publish.mjs) has no protected runner, trusted host identity or attestation of the actual D1 binding. Independent authenticated backup and account-wide quota authorities are unimplemented. A supplied descriptor, signer fingerprint, backup digest and headroom numbers cannot establish those facts. The tests use disposable Workerd D1 and synthetic evidence. There is no remote client, command-line write mode, Worker route, deploy job, release marker trigger or production signature here. The gate rejects the key from the separate [PR34 rehearsal](data-ai-roadmap-local.md).

## Fixed release

| Review item | Required value |
| --- | --- |
| [Operator manifest](../scripts/data-ai-roadmap/operator-release.json) SHA-256 | `272cbd0c3baf34b01e572d45ff93433936b8567f4f37fa94a66c9ef55247263e` |
| PR34 source commit | `7a18cd048e9722c7311e5f22e26744586d6bcc2b` |
| Source tree | `12b6fd4e4e7e8fc3562a6dc817008cb1e0cc661a` |
| Main predecessor | `92890f9d011b9b167ae2488fa610cd47e0e2b569` |
| Published projection SHA-256 | `0756eed8221d0bb10d3ca13045a0a5787023517f7a48f43be226f0c2619c2bb5` |
| [Row and source inventory](../scripts/data-ai-roadmap/local-release.json) SHA-256 | `51d7f47963fcba7cf04457dc52827febfe01ff18e72b02e5e9261f6427d61efe` |
| 53-source digest | `639e31e015e6c384b2576f1e03121f31c01ac27e41b54c785481c077b1d9589e` |
| [Standalone receipt migration](../scripts/data-ai-roadmap/migrations/0030_roadmap_receipt.sql) SHA-256 | `c8deccf5e60e4eebc0587c5cd12e11c5e698dfe715036252be136326cc4ff5ac` |

Only `published_sha256` changed from the operator manifest at `dbcd9a5e2a5486d386151a2443efa7e29193e9d1`. The [regression](../tests/roadmap-operator.test.mjs) independently rebuilds the normalized projection from the Git-rendered predecessor and checks the earlier catalog and lesson digest too. The outer manifest incorporates the unchanged signed local inventory by exact byte hash. Review the publisher commit and tree separately. A changed pin, input, target, predecessor, signer policy or mechanism requires fresh independent review.

The [database fingerprints](../scripts/data-ai-roadmap/predecessor.mjs) use SHA-256 over UTF-8 SQLite JSON in explicit order. The required predecessor is a **local expectation**. Confirm the actual published release against independent deployment records before authorizing anything.

* The ledger must contain exactly Wrangler migrations 0001–0029 in order by id. The schema after the separate receipt migration includes the ledger, tables, indexes, triggers and views. Only the engine tables `_cf_METADATA`, `sqlite_stat1` and `sqlite_stat4` are excluded. Temporary objects or disabled foreign keys stop the batch. Different DDL text can block admission even with equivalent semantics.
* The projection covers ten seed track records and System Design v2's 12 chapters, 81 path lessons, 80 step lessons, six decks, 275 cards, 147 questions, 141 links (132 for lessons and nine for questions), and 28 linked concept definitions. It requires empty System Design article and plan scopes. Rows follow primary key order and schema column order, omitting historical creation times. Bodies, serialized JSON, ownership, attribution, nullable fields, suspension and activation flags must match. Extra rows in these scopes also block admission. This proof makes no claim about other tracks' banks or learner data.
* All 26 Roadmap concepts must match authored columns including alias serialization and source. The track, chapter, lesson, article, polymorphic link and receipt scopes must be wholly vacant or exactly complete. The ID `data-ai-roadmap` and its `--` and `/` prefixes are reserved across owners, including inactive questions, cards, decks, chapter references, domain and import IDs, and weekly plan references to lessons and decks. The publisher never queries learner history. Fixture snapshots check its preservation independently.
* A primary read batch verifies the complete predecessor and all six scopes together on every inspect and replay. The single install batch compares the verified bytes again before and after the inserts. Every statement must report unambiguous primary success in one attempt with consistent change and write counters. Each scope must return its count and both integer flags. Vacancy requires zero rows and a failed match. Replay requires the exact count and a successful match in every scope. Missing, contradictory or malformed evidence blocks confirmation, including after commit.

## Prerequisites for a separately authorized window

1. Independently verify the exact publisher commit/tree, dependency lock, source tree, reviewed row inventory, hashes, migration and tests. Rehearse with Node 24, Git, tar, full local Git objects and locked dependencies. Run `npm run test:roadmap`, `npm run validate` and `npm run typecheck`. Keep CI read-only. The tests use ephemeral keys and synthetic operator evidence. No CI output grants approval.
2. Have an independent reviewer sign the **exact manifest bytes** including the final LF using a dedicated externally held Ed25519 key. Keep private material in the external signer. Authenticate its public SPKI DER SHA-256 fingerprint over a separate reviewed channel. Record owner, validity, revocation status, approval window and signed digest in protected change records. Pin the fingerprint in the protected runner. Do not accept trust configuration from the release bundle, operator request or PR. Retain the public key and signature for reconciliation. A revoked or missing trust anchor requires a new review.
3. A separate operator must verify control of the exact production account and database against the approved infrastructure inventory. Use an isolated, access-controlled, single-use runner with one primary D1 binding `DB` for `learning_os`. Attest its actual account ID and database UUID from independent provisioning evidence. Hash each literal UTF-8 identifier without a newline and compare both with the manifest. D1 SQL cannot attest binding identity. Never echo the manifest as proof of target. Abort if the host cannot guarantee this mapping, primary reads, atomic D1 batches or exclusive operator access. No such live runner is connected here.
4. Freeze competing content/schema writers, bulk jobs and deploys. Retain the snapshot-aware 0029-compatible Worker rollback floor. Verify the predecessor release, migration ledger, schema, shared concepts and vacant namespace from scoped evidence. Review any discrepancy separately, including an unexpected existing receipt. No full seed, path-triggered action or source-only merge. Main push can still migrate and deploy through the existing repository workflow. Plan that independently and exclude every seed option.
5. Create and validate the backup below. Check account-wide Free consumption, competing traffic, storage and reservation before migration and each invocation. Under separate operator authorization apply **only** the verified standalone receipt DDL once, after 0029. It lives outside the automatic migration directory. Leave the 29-entry Wrangler ledger unchanged. On ambiguous DDL acknowledgment inspect the actual table and schema before proceeding. Never drop or recreate an existing receipt table to force a match.

## Required host contract (unimplemented)

The trusted host constructs `createPublisher({ DB, target, reviewerSha256 })` once. The attested descriptor has exactly `binding`, `database_name`, `account_id_sha256` and `database_id_sha256`. Keep that capability private. Fail closed if an authorized binding host is unavailable. Do not expose a client-selected D1 handle, unconstrained SQL proxy or HTTP endpoint.

Call the returned function with two separate arguments.

* The operator supplies `{ action, reviewedSha256, revision, backupSha256, headroom }`. Enter the independently recorded digest, PR34 commit and validated backup evidence digest. Never derive approval from the candidate during invocation.
* The reviewed bundle supplies `{ manifest, signature, publicKeyDer, inventory }`. Use the raw manifest Buffer, canonical base64 detached signature, public SPKI DER bytes and the result of `readInventory()` from [release.mjs](../scripts/data-ai-roadmap/release.mjs) in a clean reviewed checkout. The compiler verifies the inventory, exact file bytes and every resulting row. No SQL or table names come from operator input.

Headroom would require fresh account-wide evidence after reserving other traffic. The local gate checks integer `checkedAt` in epoch milliseconds from the same UTC day within five minutes, `remainingReads` ≥ 500,000, `remainingWrites` ≥ 10,000, and both `databaseFreeBytes` and `accountFreeBytes` ≥ 16,000,000. These checks enforce local thresholds only. They cannot authenticate usage, reserve quota or verify actual runner limits.

| Operation | Statements | Local rows read | Local rows written | Logical changes |
| --- | ---: | ---: | ---: | ---: |
| Install | 43 | 72,762 | 583 | 154 |
| Verified replay | 13 | 26,283 | 0 | 0 |

These are disposable D1 measurements including index writes, excluding setup, DDL, backup and independent validation. Each invocation caps statements at 45 with at most one bind per statement. Row limits precede comparisons, including 8,192 cards and 4,096 questions across all tracks. SQL checks encoded sizes before aggregating. The 764,958-byte predecessor fits the 900,000-byte bind cap. Preflight above 50,000 reads stops publication. An unexpected final count or usage above 150,000 reads or 1,000 writes requires reconciliation since commit may already have occurred.

## Backup, rollout and recovery

1. Keep an access-controlled, checksummed preimage of the target identity, migration and schema definitions, published projection, 26 dependencies, vacant scoped keys and receipt state. Archive the reviewed artifact, signature and public verification material separately. Include the intended DDL and before/after schema fingerprints. Verify by restoring the scoped evidence against an isolated predecessor and comparing hashes, foreign keys, expected deltas and replay. Record the SHA-256 of the validated backup record as `backupSha256`. The gate binds this digest into the receipt. The operator is responsible for validating the external backup itself.
2. Run `inspect` on primary after the DDL. Only `vacant` permits a first install. Obtain final operator admission for `install` on that exact evidence. One 30-statement write batch repeats the guards, issues six plain inserts and verifies every projection and invariant before commit. Expect one track, seven chapters, 21 lessons, 22 articles, 102 links and one receipt. No progress or history queries are needed.
3. Record the response, usage, signed manifest, signer fingerprint, backup digest, operator and time externally. Repeat `inspect` with identical evidence and fresh headroom. Require `replay`, the same durable receipt and zero changes. Verify scoped readback and application navigation, lesson resources, articles and concept links without generating learner activity. Archive the scoped after-image with its receipt. Release the freeze only after verification.
4. On failure, malformed response, race, timeout or lost acknowledgment, stop writes and reconcile with a fresh `inspect` on primary. If inspection itself is inconclusive, keep the hold. Only a complete matching receipt, payloads and predecessor confirm replay. Verified vacancy allows a separately admitted retry from the archived signed bundle. Rehearse on an isolated copy first. Never clear rows or a receipt to simulate vacancy.
5. Any partial state, missing receipt with content, different release, unexpected schema or changed dependency blocks this publisher. Isolate the issue, compare the scoped backups and receipts offline, and review a separate additive roll-forward retaining stable IDs and all learner history. If needed, hide discovery through a separately reviewed compatible application change. Never delete a track or cascade into progress, rewind the global database by default, run a broad seed, or reset shared metadata. Leave the additive table in place even after an aborted release.
