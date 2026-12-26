# JSON restore history guard (prototype)

The existing version 1 backup excludes practice attempts. On a populated store,
SQLite `INSERT OR REPLACE` deletes conflicting parent rows and triggers foreign-key
cascades; a backup can omit later attempts altogether. The test executes the
actual authenticated Hono export/import routes against disposable SQLite with
foreign keys on. On the original 88dfea2 source it reproduces both losses.

This draft changes export to version 2 including `practice_attempts` (after their
lesson parents), and rejects populated restore targets before writing. It uses
plain INSERT, not REPLACE. Version 1 remains recoverable only in an empty staging
database and returns a warning: missing attempts cannot be reconstructed.
Version 2 requires every listed table array and every destination column, including nullable fields; unknown tables/columns, non-object rows, missing required values, invalid scalar types and duplicate primary keys are rejected in a read-only preflight. Version 1 may omit tables or newer nullable/defaulted columns. A version-omitted payload is rejected before writing rather than guessed to be a complete backup. Input is bounded to 16 MiB UTF-8 and 50,000 rows; larger backups need a separately designed staged import path. The schema check uses PRAGMA table_info and is verified in local SQLite, not against remote D1.
The intended workflow is migrate an isolated inactive target, restore and verify
exact histories, then separately approve a cutover. It is not an in-place merge.

**Not release-ready:** the read-only preflight is not a distributed write lock;
the staging target must have no other writers. Restore still uses multiple D1
batches and can be partial on relational violations (foreign keys, non-primary UNIQUE constraints, CHECK constraints), interruption or quota; structural preflight is not an atomic relational validator. Discard the
staging database rather than retry into populated state. Do not revert to the
old Worker on a populated protected store: it still accepts old replacement
imports. Versioned archive/active identity tables do not yet exist; their backup
and restore need a separate compatibility decision before activation. This
patch covers the lesson/card history fixture and does not claim full backup
completeness (e.g. track plans and AI audit logs are not exported by the current
table list). Export also reads tables in independent sequential queries, not a snapshot: concurrent study can produce an inconsistent backup. Quiesce all writers or use a separately verified staged snapshot before export, then verify exact row/ID and history manifests and foreign keys before approving a cutover.
Derived search/index state and policy-gated knowledge need their own
restore checks. No production restore or source data is needed.

Run `npm ci` then `node tests/restore-history.test.mjs` on Node 24.
The baseline reproduction was run before implementing the guard using
`node tests/restore-history.test.mjs --baseline` against the original Worker.
