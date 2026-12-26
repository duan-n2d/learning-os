# Material lesson identity prototype (draft only)

Migration 0032 is dormant: it creates a one-hop activation ledger and guards; it does not create, retire, or publish any lesson. A synthetic, single statement receipt names an existing seed lesson with its exact JSON data, distinct successor ID/slug, revised JSON, step count, and timestamp. The trigger creates the successor with the predecessor metadata and revised payload, verifies the exact derived search projection in the same transaction, then removes the predecessor search documents. An unsupported search scope, mismatched source, interruption, or competing receipt aborts the transaction. Exact replay is a no-op.

The predecessor and successor identities cannot be overwritten or deleted through normal seed UPSERT/DELETE/REPLACE. Existing predecessor attempts and progress remain bound to its ID and frozen; the successor starts independently. The new worker omits archived lessons from lists and sibling navigation, preserves direct GET and history, and returns 409 on archived progress or attempt writes. The old worker still lists archived direct routes and may return 500 on guarded writes; this is a compatibility/availability floor, not a successful rollback UX. Old clients can write valid unchanged IDs; versionless writes to an archived identity fail at the database. New attempts reject mismatched provided revision tokens. Revision checks alone do not make other unregistered same-ID changes safe.

The local Miniflare integration uses the exact existing HSK quiz before/after payload, both old and current Worker lesson handlers, synthetic progress, attempts, and derived search. Run with python and pinned npm dependencies:

    npm ci
    node tests/lesson-identity-local-d1.test.mjs

This prototype is not a release/publisher implementation. Important gates:
- Whole canonical source manifest preflight before any seed SQL is executed; reject old manifests that prune protected IDs or mutate any active ID with material changes. Late trigger rejection does not undo earlier separately committed statements. The prototype guard only covers ledger-managed identities.
- A canonical publisher must stage material B outside live lesson rows and activate only on a validated receipt; legacy seeds must not introduce unregistered successor rows. No material lesson activation on production is authorized. One-hop only, no chaining, no general metadata versioning.
- Retained archived progress/history, ledger rows, and successor exact payload must be restored together. Current independent backup draft does not yet cover this ledger or protect its ordering. Staging/cutover, account quotas, older worker read availability, browser UI, search reconciliation across the full manifest, and production D1 concurrency remain unverified. No production D1 access or deployment is part of this prototype.
The practice-attempt guard also checks collisions against existing archived attempt primary keys on INSERT and UPDATE, including OR REPLACE with recursive triggers off. Current authenticated track totals count only active lessons; old Worker summaries remain a rollback availability limitation.
