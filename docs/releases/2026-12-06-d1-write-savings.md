# Preventing unnecessary D1 writes — 2026-12-06

This schema-0014 release reduces writes before quota exhaustion. It builds on the live quota/backoff release, without migrating or seeding production. The adjacent JSON contains the deployed version and verification.

- Seed UPSERTs skip identical values in concepts, tracks, decks/cards, articles, interactive lessons, plans, chapters/path lessons and questions. Retained concept rows are preserved. Only the final existing payload for each legacy repeated question ID is emitted, retaining the prior final content/IDs; warnings remain for curriculum review.
- Progress/checkpoint and weekly-reflection saves skip unchanged updates. Mastery timestamps remain stable when the same status is submitted again. Real advances still persist; FSRS review events are not discarded.
- A successfully applied semantic setting is idempotent. A marker is written only after queue reconciliation completes so interrupted transitions can resume. Rejected embedding budgets stop counter writes before cloud inference.

Measured against the prior generator on the committed curriculum: **6,941 → 698 SQLite changes for an identical repeat seed, 89.94% fewer**. Final core payloads and IDs match. The remaining 698 changes rebuild seeded relations; this is not a completely incremental seed and not a measurement of Cloudflare billed rows/index maintenance. No production seed or quota-flood test was performed. A changed article still repairs correctly; private graph links to retained concepts and SRS state survive replay on the full-schema copy.

The schema-0014 branch passed 37 second-brain tests, TypeScript, seed replay, build and Wrangler dry run. Full main has separate graph/content-review coverage and replay verification. Production checks use health/auth and asset hashes, without user-data writes. CI now exercises the seed replay locally, preventing unchanged core rewrites from returning silently.

This reduces waste; it does not guarantee staying below an account-wide quota under arbitrary load. Server usage monitoring, relation diffing, caching/partitioning data and infrastructure sizing remain separate work. Full graph/content-review rollout is still excluded from this deployment. See [D1 operations](../d1-resilience.md).
