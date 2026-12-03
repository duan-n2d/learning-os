# Performance changes — 2026-12-03

React/TypeScript, Hono Workers, and D1 remain the application stack. Rust is a
separate, read-only content audit executable.

## Frontend

All application screens except login now load through route-level dynamic imports
and Suspense. The floating chat loads its UI and Markdown dependencies when first
opened; the launcher remains immediately available.

The production entry JavaScript shrank from **527,387 to 277,994 bytes (47.29%)**.
Using the same Python gzip calculation, it shrank from 158,536 to 88,104 bytes.
All JavaScript chunks together total 538,809 bytes: splitting postpones downloads,
and does not reduce the size of every screen combined. Logged-in pages fetch
their own additional chunks. These are build-size measurements, not production
load-time or Core Web Vitals measurements. See [build evidence](performance-evidence/build.json).

The Chinese font already uses Unicode-range subsets and `font-display: swap`.
Its loading behavior was retained; further changes need browser font-request
measurements against representative multilingual pages.

## Requests and database access

`useApi` GETs share a bounded, memory-only cache: 15-second TTL, at most 100 entries,
and shared in-flight requests. Direct `api()` calls remain uncached unless callers
opt in with `cacheMs`. Keys include the authentication identity. Responses are
cloned so a consumer cannot alter another consumer's cached data. Abortable
requests remain independent.

Writes invalidate before and after completion, token changes/401 invalidate,
and manual reload invalidates. Requests started before invalidation cannot
repopulate the cache. Existing mounted screens still use their own reload/state
updates; this is not a realtime subscription system. Other tabs have independent
memory caches and can retain data until TTL expires or they reload.

Chat history initially returns the latest 100 messages. A `before` cursor loads
older pages; the UI offers “Xem tin nhắn cũ hơn”. Regeneration and edit responses
also return a bounded latest page. The existing `(thread_id, id)` index supports
these queries. No messages are removed by pagination.

Track-filtered learn queries now use `WHERE l.track_id = ?1` instead of a nullable
OR predicate. The existing track index is sufficient; no schema migration was
added. The unfiltered learn endpoint still returns thin summaries needed for
cross-track search and progress totals, without loading lesson bodies.

A grouped-aggregation rewrite of track counters was tested against the existing
query on synthetic SQLite data. Results matched for suspended/new/due cards,
progress, plans, inactive questions, and an empty track. It did not consistently
improve current-sized data, so the existing aggregate query was retained. The
candidate and baseline are in `tests/fixtures/` for later measurements.
[SQL measurements](performance-evidence/sql.json) are local in-memory SQLite,
not network or production D1 p50/p95.

## Verification and content audit

Run from the project root:

```sh
npm run typecheck
npm run build
npm run test:performance
npm run validate
npm run content:check
cargo test --locked --manifest-path tools/content-audit/Cargo.toml
npm run content:audit:rust -- --track ai-eng --check
```

The performance tests cover cache expiry, deduplication, mutation refresh,
invalidation races, identity isolation, cancellation, retries, SQL result
equivalence, indexed learn filtering, and cursor pagination without missing,
duplicated, or cross-thread messages. Synthetic databases exist only in memory.

For the browser smoke test, install Python Playwright/PyYAML, have Chrome installed,
build the app, and serve `npm exec vite preview -- --host 127.0.0.1 --port 4181`.
Then run `python tests/browser-performance.py`. It intercepts synthetic API data;
it does not exercise the deployed Worker/D1. It verifies deferred chat loading,
100 + 20 messages in order, and an actual content-backed lesson diagram on a
390×844 mobile viewport without page overflow or uncaught browser errors.
See [browser evidence](performance-evidence/browser.json).

The [Rust CLI](../tools/content-audit/README.md) reports 10 tracks. Its initial
[whole-repository report](performance-evidence/audit-all.json) contains five
duplicate-front groups and two repeated-stem groups; the
[ai-eng strict report](performance-evidence/audit-ai-eng.json) has none. These
findings do not change any content or IDs. No claim that Rust outperforms the
existing Node validators is made: they do different work.

No production latency/load test, D1 migration, seed, or deployment was performed.
