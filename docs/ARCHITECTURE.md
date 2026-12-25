# Architecture

This describes the implemented application as of 2026-12-07. The READMEs show the main request/content flow; [feature flows](FEATURE_FLOWS.md) map each user trigger to API, AI, background work and stored state. Plans and content-review reports describe additional work separately.

## Runtime and source map

| Layer | Responsibility | Entry points |
|---|---|---|
| React SPA | Route-level chunks, study screens, Markdown, SVG lesson diagrams and chat | [App](../src/App.tsx), [screens](../src/screens/), [Diagram](../src/components/Diagram.tsx) |
| Browser API client | Bearer authentication, JSON requests, bounded GET cache and invalidation | [api.ts](../src/lib/api.ts), [request-cache.ts](../src/lib/request-cache.ts) |
| Hono Worker | `/api` routes, single-learner token check, settings, export/import | [index.ts](../worker/index.ts), [util.ts](../worker/util.ts) |
| Study logic | Today/focus planning, FSRS-7 scheduling, exams and progress | [plan.ts](../worker/plan.ts), [srs.ts](../worker/srs.ts), [exam.ts](../worker/exam.ts) |
| Learning content | Library articles, step lessons and shared concepts | [library.ts](../worker/library.ts), [learn.ts](../worker/learn.ts), [concepts.ts](../worker/concepts.ts) |
| AI | Provider selection/retry/fallback, generation/grading, persistent chat | [ai.ts](../worker/ai.ts), [chat.ts](../worker/chat.ts) |
| D1 | SQLite content and learner state; schema evolves through numbered SQL migrations | [migrations](../migrations/) |
| Build and content tooling | Node 24/npm, Vite build, YAML/Markdown validation and seed | [package.json](../package.json), [seed.mjs](../scripts/seed.mjs), [content-report.mjs](../scripts/content-report.mjs) |
| Optional tooling | Rust read-only audit and Python verification/backup/screenshot scripts | [Rust CLI](../tools/content-audit/README.md), [scripts](../scripts/), [tests](../tests/) |

The deployment uses a Worker plus Workers Assets on one origin. `/api/*` reaches the Worker first; built files and SPA navigation are served from `dist/`. The production asset and binding configuration lives in [wrangler.jsonc](../wrangler.jsonc).

## Browser requests and study data

1. The learner enters `APP_TOKEN`; the browser stores it locally and sends it as a bearer token. The Worker checks it for API routes other than health.
2. A screen loads its route chunk and calls the relevant API. Opted-in GETs share a memory cache: 15-second TTL, at most 100 entries and in-flight deduplication. Authentication identity is part of the key.
3. Writes invalidate before and after completion. Token changes, 401 responses and manual reload clear cached data. Abortable requests stay independent. This cache is per browser tab; mounted screens still perform their own state updates/reloads.
4. The Worker reads/writes D1. FSRS-7 is selected by `worker/srs.ts`; Today builds a study plan from due cards, path progress and exam-domain results.

The application is a single-learner workspace. Cloudflare Access can be placed outside it, while the current API continues to require `APP_TOKEN`. Study records use the app's existing shared database rather than separate learner accounts.

Exam creation supports track, mode, count, optional domain and approved assessment scopes. Scoped milestones check required lesson progress and choose from the allowed question pool; general tests still use their normal track/domain selection. Question IDs, option order, answers and retirement/version handling need to be reviewed together when publishing changed assessments.

New unscoped exams persist immutable question display/grading payloads in the private `exams.question_snapshot_json` column (migration 0029); `scope_json` stays NULL, so unscoped exams have no assessment metadata. Scoped exams retain their existing private snapshots in `scope_json`. Public exam responses never include the private snapshot; answers and explanations follow the existing reveal policy. Authenticated backups retain the snapshot just as they retain the existing answer bank; legacy exports without it continue normal lookup.

Apply migration 0029 before deploying the snapshot writer. An older Worker can still read unscoped rows without a false scope or a UI crash, but it ignores the new column and grades from current question rows. Older unscoped exams also have no recoverable snapshot of earlier payloads. Keep existing question IDs and grading payloads immutable when publishing changes: allocate reviewed new IDs and retire (never delete) old rows only after their replacements exist. Before publishing any changes relying on immutable snapshots, set the minimum compatible Worker rollback version to the snapshot-aware reader; do not roll back below that floor after publication. This migration does not seed course content.


## AI and chat

See [AI and RAG architecture](rag-ai-architecture.md) for lesson-aware chat and the retrieval design.

The browser sends a task to the Worker. Provider keys entered in Settings are encrypted in D1 using AES-GCM with a key derived from `APP_TOKEN`; environment secrets are another key source. Settings returns key hints. Workers AI uses the `AI` binding.

`worker/ai.ts` resolves configured providers in the selected order: Gemini, Groq, OpenRouter and Workers AI are registered adapters. Transient failures have bounded retries, then the task can move to the next configured provider. Model IDs and provider order come from settings/configuration. Account eligibility, quotas and pricing remain provider-specific; the application currently has no free-only routing policy.

For chat, `worker/chat.ts` searches personal knowledge and learning resources, including approved concept links, adds recent messages and the stored conversation summary, then calls the provider adapter. Threads, messages and feedback persist in D1. Assistant messages record provider, model, prompt version and latency in the same insert. Feedback records an optional reason and a separate, default-off consent for model-quality review. History uses a `before` cursor; initial pages contain up to 100 messages. The learner can edit/regenerate replies and save selected text as cards or a reading lesson.

Full-page chat is a route chunk. The floating launcher loads the larger chat/Markdown UI on demand. [Performance notes](performance.md) record the measured splitting/cache changes and their test limits. The README's chat screenshot uses a fixed illustrative conversation, not a live provider response.

## Content and publication

### Personal knowledge and learning agent

`/knowledge` is a separate personal source workspace, implemented by `worker/knowledge.ts` and `src/screens/Knowledge.tsx`. Source records, immutable revisions, and current text chunks are written in one D1 batch. An exact normalized-body hash rejects duplicate current bodies; revision checks reject stale edits. FTS5 indexes current chunks via triggers, and old source revisions remain available to citation links. Removing a source cascades to its revisions and searchable chunks. Saved agent answers retain evidence snapshots until those runs are deleted separately.

`worker/brain.ts` implements a bounded, read-only agent with JSON actions (`search_knowledge`, `search_learning`, `read_source`, `get_learning_progress`, `get_review_recommendations`, `answer`). It performs an initial source search and permits up to three model decisions and two further tools, within a 55-second deadline for model dispatch. Cloud provider retries/fallback may make additional transport attempts. An already dispatched Workers AI invocation cannot be cancelled by this application. The selected endpoint receives only bounded tool results; no arbitrary SQL, URL fetch, shell command, or write tool is exposed. This is application-level tool orchestration, not a connected MCP client/server.

The inbox agent and ordinary chat retrieve personal sources plus library articles, step lessons, path lessons, decks and active questions through shared lexical/approved-concept retrieval. Personal-source retrieval can additionally use vector search after explicit workspace consent. Graph traversal is bounded to one hop and curriculum retrieval remains lexical/graph-based. The agent also exposes read-only `search_learning` and `get_review_recommendations` tools, keeping `[L...]` evidence snapshots alongside personal `[K...]` evidence. Cloud mode uses the existing provider adapter; explicit local mode calls an operator-configured OpenAI-compatible endpoint, uses only keyword/graph retrieval and never falls back to cloud. The Worker cannot reach a user's laptop through its own `localhost`; run the backend next to Ollama or provide a separately authenticated private connection. This release does not implement the proposed laptop job connector. Local inference does not make a hosted D1 database local.

`worker/knowledge-graph.ts` implements explicit AI labeling proposals, canonical-name matching, exact quote validation and transactional user approval. Current-version approved links bridge the personal source to `content_concepts`; source-backed graph edges do not overwrite curated `concept_edges`. `worker/learning.ts` hydrates bounded cross-content evidence and read-only recommendations from latest difficult/forgotten reviews or incorrect submitted exam answers. The UI supports reviewing/remapping suggestions and revoking links. Source edits hide historical links from retrieval. Migration 0015 adds these tables without reindexing or seeding the curriculum; see [flow, consent, write costs and limits](learning-graph.md). This is a reviewed D1 graph, not a live Neo4j/MCP service.

`worker/knowledge-import.ts` adds URL import jobs backed by D1 and Cloudflare Queues. `worker/knowledge-fetch.ts` fetches only operator-approved exact HTTPS hosts, validates every redirect and bounds time/bytes/content type. `htmlparser2` statically extracts a review draft without executing scripts or fetching document resources. Preview jobs are separate from searchable sources. Confirming a draft atomically writes source/revision/chunks and marks the job saved; an identical current source can be reused. Queue messages contain IDs only. A lease token prevents duplicate/stale delivery writes; transient fetches retry up to three attempts, and a five-minute scheduled handler repairs stranded jobs. The local environment has an emulated Queue. No LLM is used for extraction. See [limits and operational setup](second-brain.md).

`worker/semantic.ts` provides consent-controlled BGE-M3 embeddings and a dedicated 1,024-dimensional cosine Vectorize index, with a `track_key` metadata index. Hybrid retrieval fuses lexical/vector ranks, then hydrates versioned vector IDs through current D1 rows and track conditions. Stale/deleted IDs cannot return obsolete source text. A durable per-source job/generation and ID journal coordinate save/delete, Queue retries, index visibility and eventual cleanup. Offline/local-agent retrieval avoids cloud embeddings. Cloud errors, bounded query time and exhausted allowances retain lexical fallback; see [privacy, setup and operational limits](second-brain.md).

JSON export/import includes personal source records, all revisions, current chunks, saved agent runs, import jobs/drafts and vector job/ID records; external Vectorize values are rebuilt separately. FTS shadow tables are maintained by chunk triggers. These tables are independent of content seeding. Further work includes PDF ingestion, user-controlled long-term memories, confirmed write tools, and per-user authorization before shared hosting.

`content/tracks/<track>/` holds deck/question/path/learn/month YAML and library Markdown. `content/concepts/` is the shared concept registry. The Node tools validate references and schemas; seed writes content to D1. User-created/imported material has its own source and is kept when seed content is reloaded. Data-platform articles can be synchronized with [sync-knowledge.mjs](../scripts/sync-knowledge.mjs); local edits need coordination with the upstream source.

Rust is an optional, read-only audit executable. It reports counts, normalized duplicate candidates and reference errors as JSON. Its scope differs from the Node validators and manual semantic/teaching review. It does not connect to D1 or alter content/IDs.

A local worktree can contain unpublished proposals and QA artifacts. A release should select the reviewed inputs and verify identity/assessment compatibility before committing them. The [release records](releases/) identify published batches and their evidence; content-review receipts do not by themselves indicate production publication.

## Local environments

`npm run dev` creates `dist/` if necessary, then runs Wrangler with `--env local` on 8787 plus Vite. Vite proxies `/api` to Wrangler. `db:migrate:local` and `seed:local` target that same named local environment, which has local D1 and no Workers AI binding. Provider keys can be set through `.dev.vars` or Settings.

`npm run dev:remote-ai` uses the default Wrangler config, including the AI binding and built `dist/` assets. Its local D1 identity differs from the offline environment's configured database ID. To prepare both local configurations with the same seed inputs:

```sh
npx wrangler login
npm run db:migrate:local
npm run seed:local
# seed:local also writes the ignored .seed.sql file.
npx wrangler d1 migrations apply learning_os --local
npx wrangler d1 execute learning_os --local --file .seed.sql --yes
npm run build
npm run dev:remote-ai
```

These D1 commands use `--local`; the AI binding requires the Cloudflare account. UI changes need another build when using this default-config Wrangler command. No cloud inference is needed to build the app or capture the fixture-backed README screenshots.

## CI, deployment and backup

[deploy.yml](../.github/workflows/deploy.yml) checks a checkout with Node 24: `npm ci`, content validation, TypeScript checks, Worker tests, question-retirement tests and a production build. Pushes to `main` and manual runs can then build, apply remote D1 migrations and deploy. Content is **not seeded on push**; a manual workflow run needs `seed_content=true`, or the operator runs the seed command explicitly after review. The deployment steps run when `CLOUDFLARE_API_TOKEN` is configured; pull requests run checks without deployment.

[backup.yml](../.github/workflows/backup.yml) is opt-in through `BACKUP_ENABLED`. Its Python job obtains the app's JSON export and uploads it to a private Hugging Face dataset. The JSON export has a table allowlist and omits encrypted provider-key rows. JSON import inserts/replaces supplied records. After adding FTS5, SQL snapshots require `--compatibility sqlite3_cli_only`; these include encrypted key rows but cannot be directly imported into D1. Use JSON restore on a migrated database for application data; see [backup limits and recovery](second-brain.md). Changing `APP_TOKEN` changes the derived key needed to decrypt keys stored through Settings.

## Screenshots

[Preview assets](screenshots/README.md) are captured from the actual built SPA using deterministic API fixtures. No production learner records or provider keys are needed. The capture metadata records source and image hashes, viewport/theme settings and intercepted request counts. Runtime QA image collections under track practice directories are separate from these README assets.

### Versioned question corrections and historical review evidence

The English question-only reconciliation uses 40 stem-ID replacements from the reviewed source records and 28 explicitly fingerprinted versions for existing stems whose rendered payload changed (20 options/answer changes, eight explanation-only changes). `content/identities/questions.json` records every old-to-active mapping. The version ID is SHA-1 truncated to 16 hex characters over `base_id + NUL + SHA-256(payload)`; the payload is the JSON array of domain, type, stem, serialized displayed options, serialized grading answer, explanation, and numeric difficulty. The original stem-derived shuffle seed stays unchanged. The seed validates the fingerprint, unique base/version IDs, exact source presence, and matching retirement before it emits SQL.

Only an explicit full content seed inserts and activates the new rows and deactivates historical ones after verifying a same-track active seed replacement. Old rows and their existing concept links are retained for exam review and concept evidence; active concept browsing and practice exclude them. Prior exam snapshots and attempts are not rewritten, and old question IDs remain valid for legacy readers. This does not recover already-mutated content from an earlier seed. A later payload revision must create a new deterministic version and explicitly retire all superseded IDs to the final active replacement; never edit the existing fingerprint to disguise a reused ID.

Deployment of source alone does not publish these questions. Before any actual seed, verify the exact published D1 manifest and rollback floor: migration 0029 and the snapshot-aware Worker with the active-only concept browsing fix must remain available; do not roll back to a pre-reconciliation seeder (which could reactivate or overwrite a historical identity). Exercise the exact previously published source and candidate SQL in disposable SQLite using `EN_BASELINE_SQL`, `EN_CANDIDATE_SQL`, and `EN_RAW_CANDIDATE_SQL` with `node --test --test-name-pattern "English versioned bank" tests/second-brain.test.mjs`. The raw candidate is the reconciled question source emitted with the pre-version seed script. Validate old and new active IDs, answer evidence, progress, zero-write replay and foreign keys before considering a separately authorized content seed. The article, learn and path portions of the older English PR are deliberately excluded.

For mastery only, the manifest explicitly groups 54 same-item histories: the 28 fingerprinted versions and 26 reviewed stem copyedits. The 14 substantive replacements are separate questions, not aliases. The distinct-positive-question threshold resolves each lineage member to its stable logical root, while raw correct/wrong counts, attempt IDs, and review events stay unchanged. Future repeated revisions extend the existing lineage group with every concrete version and retire to its single active member; validation rejects overlapping or disconnected groups. This avoids granting mastery from answering the same item twice solely because it was revised.

A full guarded retirement seed also suspends only the generated `m_<question-id>` mistake card in the exact matching track's mistake deck when the old seed question is inactive and its replacement exists. Card rows, scheduling and review logs remain unchanged apart from suspension. A historical exam still grades against its original question; an incorrect retired response cannot create or re-enable the mistake card or reset its state. Explicit review/reset/edit/delete of an archived generated mistake is rejected. New active replacement mistakes retain normal SRS behavior, and user-owned cards are unaffected. Keep this Worker version in the rollback floor before publishing content.

The active-card identity predicate additionally excludes any proven retired generated mistake from review queues, new/due counts, deck/track availability, planning, and recommendations, even if an older migration left its card unsuspended or its ID is not in the current manifest. It requires the exact generated card source, exact mistake-deck ownership, and a present inactive question row; missing questions and user-owned/wrong-deck ID collisions are not inferred to be retired. Historical review logs, progress and exported rows remain available, and no additional seed suspension or backfill is performed for older unmapped records.
