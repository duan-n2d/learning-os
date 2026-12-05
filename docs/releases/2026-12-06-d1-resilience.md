# D1 resilience release — 2026-12-06

The schema-0014 release branch adds D1 quota handling to the existing live media feature set. It does not introduce the pending graph/content-review schema, seed curriculum or re-embed the corpus. See the adjacent JSON receipt for the deployed source/version and verification.

Included: deploys no longer seed content automatically; quota errors produce HTTP 503 with a stable code and retry hint; an isolate-local cooldown reduces repeated queries; Queue quota retries back off instead of retrying every 30 seconds; operator flags pause writes/background jobs without a migration. Rejected semantic search budget attempts stop writing counters. The existing frontend displays API error text and does not automatically replay writes.

Checks: TypeScript, validate/content registry, production build, Wrangler dry run, and **35 test groups** for the schema-0014 branch. Main's implementation with graph/content review passes **54 test groups**. Quota behavior is tested with injected D1 errors, not by deliberately consuming production quota. The live service is verified with read-only health and static asset checks. No user curriculum, QA image corpus or backup SQL is included in these commits.

Production rollout investigation found that a small SELECT succeeded but a renewed migration attempt still returned Cloudflare **7500, daily row write limit exceeded**. A subsequent read-only probe found no 0015/0016 migration records or new graph tables. The independent review secret is configured, but full graph/content-review deployment remains blocked on successful migrations. Successful reads alone are not evidence that writes are available.

A private backup of 38 base tables was exported without FTS virtual/shadow tables, restored into isolated SQLite, FTS rebuilt, both pending migrations applied to that copy, and foreign keys checked. The dump, signed download links and secret values remain outside Git. Production migration was attempted only after this rehearsal; the quota failure was not followed by repeated migration retries.

Limits: no distributed/account-wide circuit or usage gauge; no complete offline mode or automatic replay of unsaved requests; no automatic paid upgrade. Emergency read-only mode prevents API mutations, but cannot make D1 reads succeed when Cloudflare rejects queries. See [the operating runbook and capacity options](../d1-resilience.md).
