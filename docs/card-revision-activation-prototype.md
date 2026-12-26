# Dormant card revision activation prototype (draft)

This is a **local prototype, not a release or seed plan**. Migration 0031 adds an empty ledger and triggers. No curriculum or existing retirement mappings are changed. No runtime or script invokes activation. Do not activate or merge this draft until the gates below pass.

## Activation contract

A future reviewed publisher supplies a stable predecessor ID, distinct unused seed replacement ID, same seed deck and exact seed track, exact canonical predecessor payload, validated replacement payload, and stable activation timestamp. Payload JSON array is `[front,back,reading,han_viet,example,tags,position,extra]`; the predecessor must exactly equal `json_array` of the stored row. The ledger insertion is a single SQL statement; the trigger validates identity and snapshot, suspends predecessor, inserts the new card with an independent schedule, then records the relationship. Any failed statement rolls back both changes. The ledger retains and protects parent deck/track ownership (including REPLACE/cascade via FK), while name and description changes remain allowed; an empty ledger freezes no parent. Exact identical receipt retry checks current seed ownership before ignoring the insert; conflicting retry/chain/collision is rejected. No static map entry is added, so the old card remains visible until the entire statement succeeds.

The SQL guards block changes, deletion and replacement of both card payloads, and block writes/delete/replacement of the predecessor's state and review history. This includes old worker review/reset and FK-cascading deletion on the tested connection with foreign keys enabled. The new worker returns 409 for direct review/reset/delete/update of an archived ID before mutation. A legacy worker fails closed at the DB boundary instead of silently modifying history; its error may be generic rather than actionable. New card review history is independent. This prototype forbids revision chains and freezes both cards' payloads, including suspension; future lifecycle controls need design.

## Local evidence

```sh
npm ci
node tests/card-revision-activation.mjs
npm run typecheck
npm run validate
```

The fixture uses the actual seed generator (emit only), actual bundled Worker queue/review/reset functions and disposable in-memory SQLite with foreign keys enabled. The rollback bundle removes only the new ledger lookup, recovering the base card identity source. It checks unchanged example-only update, wrong deck/track or payload, pre-activation ownership mismatch, guarded parent source/track changes and allowed display metadata, collision, injected failure inside activation, both worker queues and correct rendered front/back, exact retry/no writes, stale review/reset, direct history mutation, REPLACE and FK cascade, old seed failure, independent replacement review and FK integrity. It does not run production Wrangler or use user history. Migration replay means normal tracked migration application, not arbitrary re-execution of DDL.

## Explicit release gaps

- Independently prove D1 migration/trigger semantics, transactional behavior with actual Worker API and concurrent stale review queued before activation (including status/reload), not merely a SQLite adapter. Verify the previous deployed worker exact artifact; the rollback bundle is a source-equivalent approximation, not a deployed-version test.
- The activation function is not connected to a source manifest, seed path or route. Validate canonical replacement IDs and ownership against reviewed source and track/deck, including canonical source matching, semantic and JSON field constraints, before any activation. Existing legacy static retirements are unchanged and not covered by new ledger. Existing seed is deliberately blocked on protected card IDs even when payload matches; replay of the activation receipt is zero writes, not a full old seed no-op. Require whole-batch preflight/transactional seed behavior before publication; earlier unrelated statements may have applied when old seed fails.
- The current JSON backup/import omits this ledger and practice attempts. It has parent REPLACE and multiple batches: testing FK-blocked deletes does not establish a safe populated restore. Before activation require a versioned export including ledger, both revisions and histories, a tested fresh restore with correct suppression and schedule, and an old backup populated-store preflight refusal before any writes (or a verified atomic safe merge). No production restore. Rollback must retain the guard migration and data; never roll back by dropping the ledger/triggers or restoring the whole database.
- A staged release must first deploy compatible code/schema without any activation. After the above gates pass and publication is separately approved, activate exact reviewed pairs only. Rollback floor is the guard-bearing runtime and retained schema; older workers fail closed for archived direct writes under the tested SQLite adapter but their availability/error handling has not been established.

No content seed, schema deployment or live activation is part of this draft. Do not close legacy content PRs based on the prototype.
