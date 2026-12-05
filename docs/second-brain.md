# Personal knowledge and learning agent

Open **Library → Kho kiến thức cá nhân**, or `/knowledge`. Add a title and note, paste Markdown, or choose a `.md`, `.markdown`, or `.txt` file. A source may belong to a track or remain general knowledge. A URL records provenance; it is not automatically fetched. Current limits are 60,000 UTF-16 characters per document and 240 KB for a file selected in the browser.

Saving makes the source immediately searchable. Each changed save creates an immutable revision and atomically replaces current searchable chunks. Identical normalized bodies are rejected across current sources. This checks exact equality, not semantic duplication or correctness. Historical versions can be opened from a source page. Deleting a source removes its revisions and index; old agent runs keep their own evidence snapshots until deleted through the run history.

## Import public URLs

Choose **Nhập từ URL** in the knowledge inbox, paste a supported HTTPS URL, and optionally choose a track. The request creates a durable import job and sends only its ID to Cloudflare Queues. You may close the browser: the worker downloads and statically parses the page, then saves an editable draft. The agent cannot search that draft. Review the title/body and choose **Xác nhận lưu vào kho** to create the source and index atomically. If the exact body is already stored, the job links to that source without overwriting its metadata. Approval is idempotent. Deleting an import removes its job/draft, not a source already saved from it.

The initial exact host list is shown in the form: Python, MDN, Cloudflare, Ollama documentation, English/Vietnamese Wikipedia and raw GitHub files. Operators can replace it using `KNOWLEDGE_IMPORT_HOSTS` (comma-separated hostnames, no wildcard). Add only trusted public hosts under operator control; this is not unrestricted web browsing or a DNS-pinning proxy. URLs must use HTTPS/443 without credentials; IP literals and local/special-use names are rejected even if listed. Every redirect is validated against the same host list. No app credentials/cookies are sent, no page scripts run, and document links/resources are not loaded.

Downloads allow at most three redirects, twenty seconds for network transfer, 512,000 bytes and 60,000 extracted UTF-16 characters. Only HTML/XHTML, Markdown and plain UTF-8 text are accepted; PDF, authenticated pages and JavaScript-rendered content are not supported yet. Large content fails explicitly rather than being silently truncated. Static extraction favors `main`/`article`/`role=main`, removes common navigation/hidden/script content, preserves code indentation, and produces a draft you should check for completeness. Complex page layouts may need manual editing.

Transient network/429/5xx errors retry up to three fetch attempts; permanent errors remain visible with a manual retry action. A ninety-second lease and compare-on-token writes prevent a stale worker from overwriting a newer result. A five-minute cron dispatches up to ten stranded jobs per run after an enqueue/worker crash. Imports have a separate allowance of six starts/retries per minute and thirty per day. Restored pending jobs can resume through that recovery path. URL extraction does not call an LLM.

Before first deployment, create `learning-os-knowledge-import` with `npx wrangler queues create learning-os-knowledge-import`. `wrangler.jsonc` wires its producer/consumer and cron; the local environment uses the emulated `learning-os-knowledge-local` Queue. Apply migration `0013_knowledge_import_jobs.sql`. JSON backup includes jobs and draft bodies. `tests/knowledge-import-browser.py` exercises local Queue/D1 with actual public HTTPS downloads (no API/model fixtures); use the same preview/backend ports as the inbox browser test and its documented test token, with a separate persistence directory.

Ask the inbox agent a question such as “Đối chiếu ghi chú Kafka của tôi và đề xuất bài tập 20 phút.” It first searches personal sources, then may search again, expand a discovered source, or inspect counts of mastered lessons and due cards. Replies show evidence references with source version/position, the actual snippets supplied, and the tool trace. Retrieved evidence is not proof that every generated assertion is correct. Progress counts reflect app records, not an independently assessed proficiency level.

The agent cannot edit documents, create cards, change grades, or schedule work. Plans and flashcards in a reply are drafts. Runs persist in D1 and can be reopened/deleted. It shares the chat request limits (12/minute, 100/day). Each run allows three model decisions, two additional tools, up to twelve evidence chunks, and a 55-second dispatch deadline. Provider fallback/retry can add transport attempts within the deadline. A Workers AI call already in flight may continue after the application stops awaiting it. No monetary budget enforcement is implemented yet.

## Local LLM

The inbox mode selector distinguishes cloud from local. In cloud mode, the question and retrieved source/progress data may be sent to configured providers. In local mode, only the backend's configured endpoint is called; missing configuration, malformed output, or local failure returns an error without cloud fallback. This selector applies to the inbox agent; other AI features keep their existing provider settings.

With Ollama and the **backend on the same machine**, add these operator settings to the ignored `.dev.vars` file:

```dotenv
LOCAL_AI_URL=http://127.0.0.1:11434/v1/chat/completions
LOCAL_AI_MODEL=your-installed-model
LOCAL_AI_KEY=ollama
```

Choose an installed model that reliably follows JSON instructions, start the backend with `npm run dev`, then select **LLM local** in the inbox. The application uses a validated JSON-action protocol, so native model tool-calling support is not required. Local latency and quality depend on the model, context size, and hardware; no model is downloaded automatically.

An online Cloudflare Worker cannot call your laptop's localhost. Running local inference for the hosted app needs a separate authenticated connector, which is not included in this version. Hosting documents in D1 still stores them remotely even when inference is local. Fully local operation requires local backend/storage as well. The endpoint is an environment setting; browsers and model actions cannot supply a replacement destination.

Ollama exposes [OpenAI-compatible endpoints](https://docs.ollama.com/api/openai-compatibility). This implementation does not require an additional agent framework or a Rust rewrite.

## Storage, verification, and next increments

Apply migration `0012_personal_knowledge.sql` with the existing migration commands before running the new backend. Source, revision, chunk and agent-run tables are included in JSON export/import. FTS5 shadow tables are derived from chunk writes. The source tables are not seed-managed and no curriculum IDs need to change.

**Backup format matters after this migration.** A standard D1 SQL export cannot include virtual tables. Cloudflare now supports `wrangler d1 export learning_os --remote --compatibility sqlite3_cli_only --output snapshot.sql`, but that dump is for SQLite tooling and **cannot be directly imported into D1**. Use the app's JSON export/import on a migrated database for the supported application restore path; the round-trip tests include source versions and FTS integrity. Keep private SQL snapshots for inspection/disaster recovery, and retain the backup made before this migration. JSON backup intentionally excludes encrypted provider keys, so configure those separately when restoring to another environment. See [Cloudflare's virtual-table export announcement](https://developers.cloudflare.com/changelog/post/2026-11-12-d1-export-virtual-tables/).

Run `npm run test:brain` for SQLite-backed API/tool-loop tests. Model outputs in those tests are fixtures: they verify orchestration, failure behavior and data handling, not live model answer quality. `tests/second-brain-browser.py` runs the built UI against a task-owned local Wrangler/D1 instance and a local HTTP model fixture, exercising actual network calls and tool dispatch without using cloud inference.

For that browser test, serve the production build with Vite preview on `127.0.0.1:4197` and proxy `/api` to the task-owned Wrangler instance on `127.0.0.1:8794`. Give Wrangler the test token and endpoint/model specified in the test's header. The test itself hosts the HTTP model fixture on port 8795. Put its screenshots and JSON output in a temporary directory, not the source tree. Do not point the test at production.

Next increments: PDF extraction and richer document formats; semantic retrieval and retrieval evaluations; links to existing notes/library; reviewed long-term memory and confirmed write actions; a laptop connector and MCP integrations. The current application remains single-learner. Adding more people requires identity-based isolation across sources, search, tools, backups and model context; adding a user ID only to the interface is insufficient.
