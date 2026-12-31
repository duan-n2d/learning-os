# Data & AI Roadmap local release rehearsal

Run `npm run test:roadmap` from the repository root with Node 24, Git, tar and the locked dev dependencies. Use `npm ci --offline --ignore-scripts --no-audit --no-fund` with a populated cache for offline setup. The local Git object store must include `92890f9d011b9b167ae2488fa610cd47e0e2b569`, `7a18cd048e9722c7311e5f22e26744586d6bcc2b` and the [exporter's reviewed revision](dylxn-export.md). The dedicated PR and manual CI job runs this proof, the exporter and the separate [operator gate regression](data-ai-roadmap-operator.md) with full checkout history and read-only repository permissions.

## Admission for this one install

Review the exact source and row inventories in [local-release.json](../scripts/data-ai-roadmap/local-release.json) against the approved merge. The original rehearsal entry point is `sandbox.publish({ revision, reviewedSha256 })` on an `openSandbox()` instance. Its backing database is disposable, local Miniflare/Workerd D1. The test provisions the predecessor, supplies the explicit pair below and disposes the sandbox. This rehearsal has no remote target, Worker route, production migration, path-change trigger or publish workflow.

| Input | Pinned value |
| --- | --- |
| Source revision | `46ea2b61420d47a2afeb3ac740e35b59dc981bc1` |
| Reviewed manifest SHA-256 | `51d7f47963fcba7cf04457dc52827febfe01ff18e72b02e5e9261f6427d61efe` |
| Source SHA-256 | `639e31e015e6c384b2576f1e03121f31c01ac27e41b54c785481c077b1d9589e` |

* The manifest pins the merge of `92890f9` with `5bdc744`. The publisher checks the detached Ed25519 signature over the exact manifest bytes and requires the compiled-in digest and explicit operator pin. The disposable signer was generated in memory and discarded. This signature exercises local admission only. It confers no human or production authorization.
* The source digest covers compact UTF-8 `JSON.stringify` of the sorted path-to-blob-SHA-256 object. All 27 track files and 26 referenced concept YAML files were checked against the merge. Admission reads that exact byte inventory from the local checkout once, requires regular files and rejects extra track paths. The compiler uses the verified bytes. A changed, missing or reverted input requires separate review. Do not calculate an approval from the candidate at invocation time.
* The row hashes were derived independently from the merge's emitted seed output in disposable SQLite. Each hash covers compact UTF-8 JSON for a full row in schema column order. New timestamps are fixed to the merge time (`1798705056000` ms). Links use the composite key `content_type:content_id:concept_id`. Authored concept payloads include `id, title, kind, summary, aliases, source`. The existing creation time stays untouched. The publisher never imports or executes the seeder.
* Version 1 supports only an empty roadmap namespace or a fully verified replay. A partial install, extra scoped row, mismatched ID payload, conflicting or missing dependency, different receipt, downgrade or revert must stop. Investigate the conflicting data separately. Do not clear a receipt, prune, run a full seed or change a shared definition to force acceptance.

## Write boundary and retry

Migrations 0001–0029 define the predecessor. The five destination tables come from 0001, 0002, 0003 and 0008. Chapters and lessons have globally unique IDs. Progress and history can cascade on deletion. Concept links have a concept FK and no FK to their polymorphic content owner. The step-search triggers in 0027–0028 operate on `learn_lessons` and its derived documents. This release adds only guided path lessons.

| Curriculum table | New rows |
| --- | ---: |
| tracks | 1 |
| chapters | 7 |
| lessons | 21 |
| articles | 22 |
| content_concepts | 102 |
| **Total** | **153** |

There are **zero new curriculum dependencies**. All 26 shared concepts must already match byte for byte, including serialized alias order and whitespace. No concept, edge, deck, question, progress or history writes are allowed. #35's `--sysdesign-only` includes concept upserts capable of changing shared metadata. Its deploy job also treats a diff to the System Design release marker as a publish request. This prototype uses neither mechanism.

The sandbox provisions one separate bookkeeping table, `roadmap_local_receipt`. Its one row binds track, version, revision and both digests so a retry after an ambiguous response can verify the completed install. The 32-statement read batch checks dependencies and all six scopes. On first install, one 70-statement D1 batch repeats the checks, inserts the five bound row sets and the receipt, then verifies every payload and dependency before commit. A failed SQL guard aborts the batch. After a failure or lost response, retry the same pair in the same sandbox. Replay checks the receipt and every row with zero changes.

The invocation budget counts each prepared statement, including guards, against 1,000. Install uses 102 and replay 32. Fixture setup and independent inspection are outside the publisher. This is local statement accounting, with no estimate of billing, production limits or remote performance.

## Evidence and boundaries

[The fixture](../tests/fixtures/roadmap-main.mjs) renders the pinned predecessor into in-memory SQLite, then loads the resulting curriculum into migrated D1. [The test](../tests/data-ai-roadmap.test.mjs) adds unrelated content, progress, reviews, practice, an inactive question and exam history. It compares hashes of all old D1 rows, including row IDs where present, timestamps, search tables and shadow data. It compares every addition with the signed inventory, checks foreign keys, injects errors at and after receipt insertion, retries, and exercises replay before and after new progress.

The proof covers values exposed by this schema and runtime. It assumes a trusted checkout, unchanged local schema and disposable storage. It does not establish production database state, page-level file identity, independent reviewer identity or a persistent rollback ledger across fresh sandboxes. Future releases, alternate schemas, durable approval and key custody, deployment, backup and recovery would each need separate review.
