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
Version 2 requires every listed table array and every destination column, including nullable fields; unknown tables/columns, non-object rows, missing required values, invalid scalar types and duplicate primary keys are rejected in a read-only preflight. Version 1 may omit tables or newer nullable/defaulted columns. A version-omitted payload is rejected before writing rather than guessed to be a complete backup. Input is bounded to 16 MiB UTF-8 and 50,000 parsed rows. Actual imported rows are conservatively capped at 500 for this prototype; larger backups are refused before any mutation and require a separate offline staging path. The schema check uses PRAGMA table_info and is verified against local SQLite and local D1, not remote D1.
The intended workflow is migrate an isolated inactive target, restore and verify
exact histories, then separately approve a cutover. It is not an in-place merge.

**Not release-ready:** the target must remain isolated from all other writers and
never be promoted automatically. The bounded path uses one D1 batch, with an
in-transaction occupancy guard before all INSERTs; it has at most 41 schema
reads, 44 emptiness probes and one batch call. Local D1 tests verify rollback
on an invalid foreign key, exact v2 roundtrip, 500-row success, over-limit
refusal before writes, and competing disjoint imports. This does not establish
remote D1 CPU/size/quota headroom, nor snapshot consistency or production
cutover safety. Do not revert to the old Worker on a populated protected store:
it still accepts old replacement imports.
Versioned archive/active identity tables do not yet exist; their backup
and restore need a separate compatibility decision before activation. This
patch covers the lesson/card history fixture and does not claim full backup
completeness (e.g. track plans and AI audit logs are not exported by the current
table list). Export now reads all 41 listed tables in a single D1 batch, retaining key filtering. The local Miniflare regression interposes a synthetic successor lesson, progress, and attempt after the lesson read: the original sequential route yields a dangling successor attempt, whereas the transactional route exports the pre-write state. The fixture has 757 lessons; the database has 758 after the interposition. This checks local behavior, not remote capacity or the integrated revision-ledger restore protocol. Quiesce all writers or use a separately verified staged snapshot until remote response size/time and full lineage coverage are verified; verify exact row/ID and history manifests and foreign keys before approving a cutover.
Derived search/index state and policy-gated knowledge need their own
restore checks. No production restore or source data is needed.

Run `npm ci` then `node tests/restore-history.test.mjs` on Node 24.
The baseline reproduction was run before implementing the guard using
`node tests/restore-history.test.mjs --baseline` against the original Worker.

Run node tests/restore-local-d1.test.mjs with locked Node 24 dependencies for the actual local Miniflare/workerd D1 regression. Each database is synthetic and in-memory, with no remote bindings, and disposed on exit.

## Semantic index boundary (local staging prototype)

D1 JSON is not a Vectorize snapshot. A restored database must not inherit
external vector IDs, indexing jobs (including leases or visible revisions),
or prior semantic cloud consent (both enabled and applied settings).
The inline staging importer discards these derived entries after the unchanged
500-row admission check; it reports the actual inserted row count and an explicit
warning. Authored sources, revisions, and chunks remain. The existing content
review gate controls lexical retrieval; an unreviewed restored source is not
silently trusted under required policy.

A synthetic test exercises authenticated export/import using the actual Hono
handlers, SQLite migrations, and a fake empty Vectorize binding. It creates a
ready source and a queued source through the existing API, verifies clean
target status, no job dispatch or embedding/query calls, and allowed lexical
fallback only under the applicable content policy. No real index is touched.
Production staging must use an independently isolated vector index/namespace,
verify content review and obtain fresh explicit opt-in before any rebuild.
No cutover or remote recovery is authorized or demonstrated by this test.
