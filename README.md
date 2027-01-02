# learning-os

**English** · [Tiếng Việt](README.vi.md)

A personal study desk on the web. Open it in the evening and it tells you what to review, what to learn next, and how long it will take.
The repository includes ten tracks: English, French, Chinese, German, AI engineering, data engineering, Databricks, Microsoft Fabric DP-600, Kafka, and system design. Content is reviewed and published in batches; a track's presence does not mean its full curriculum has been accepted.

- **Today** — a standard app shell (sidebar, main column, side rail). The app plans tonight's session (due flashcards → next lesson on your path → a short test on your weakest exam domain) and estimates the minutes.
- **Focus session** — one 25-minute block with the lesson guide, links to the material, and an auto-saving scratch note.
- **Learning path** — chapters and lessons per track, marked as in progress or mastered.
- **Step-by-step lessons** — explanations, interactive SVG diagrams and short checks; separate from path guides and reading articles.
- **Concepts** — shared definitions and prerequisite/related links across tracks, stored in the content registry and D1.
- **Notes** — long-form notes linked to lessons; turn a note into flashcards with AI.
- **Review** — flashcards scheduled with FSRS-7, including mistake-question cards with multiline choices; read aloud, Chinese characters in a 田 practice grid, pinyin, IPA and Sino-Vietnamese readings.
- **Short tests** (graded per question) and **timed mock exams** weighted by the exam blueprint; wrong answers become flashcards; AI grades written answers.
- **Learn from mistakes** — submitted answers link to mapped concepts, related lessons and a concept-specific short test; essay results can be revised against the same prompt with prior drafts visible.
- **Library** — reading articles (grammar guides, concept explainers, exam strategy) in Markdown, searchable, with a table of contents, read/unread tracking and "make flashcards from this article" with AI. The data-engineering articles are synced from [learning-data-platform](https://github.com/duan-n2d/learning-data-platform) with `node scripts/sync-knowledge.mjs`.
- **Import** — upload your own CSV/YAML/JSON/Markdown or paste text; preview first, then import. Each upload can be removed as a unit.
- **Tests** — one page to start a short test or a mock exam for any track.
- **AI chat** — a full conversation page and a floating assistant, saved history with pagination, edit/regenerate/feedback controls, topic-map and understanding-check prompts, and actions to turn an answer into cards or a reading lesson. Replies can use keyword-retrieved articles and concepts from the selected track.
- **Weekly review** — a timetable, submitted-answer and card-review evidence, current concept gaps, and three reflection questions. No streaks, no badges.

The interface and teaching explanations are in Vietnamese. Code and schema field names are in English; this README is also available in Vietnamese.

Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · **[Feature triggers and processes](docs/FEATURE_FLOWS.md)** · Plan: [docs/PLAN.md](docs/PLAN.md) · Design: [docs/DESIGN.md](docs/DESIGN.md) · API: [docs/API.md](docs/API.md) · Writing content: [content/README.md](content/README.md)

## Demo preview (2026-12-05)

Actual React UI captured on 2026-12-05 with deterministic demo API fixtures. These images document that build and may differ from the latest deployed UI. Study counts, progress and conversation text are illustrative. No personal data or live AI responses are shown. [Capture script and metadata](docs/screenshots/README.md).

![Today on desktop: study plan, tracks and weekly activity](docs/screenshots/today-desktop.png)

<details>
<summary>Mobile, diagram lesson and AI chat</summary>

<img src="docs/screenshots/today-mobile.png" width="320" alt="Today on mobile with the six-tab navigation" />

![Step-by-step lesson with an SVG diagram in dark mode](docs/screenshots/lesson-desktop.png)

![AI chat page with an explicitly illustrative conversation](docs/screenshots/chat-desktop.png)

</details>

## Architecture

The app runs as a React SPA plus a TypeScript API on Cloudflare. Node handles development/build/content tooling; the optional Rust CLI audits content locally. The diagram shows the main runtime and publication paths; the [feature-flow guide](docs/FEATURE_FLOWS.md) follows each user action through the API, background jobs, AI and stored state.

![Cloudflare architecture: React SPA, Worker API, D1, Queue, Vectorize, AI adapters, and content pipeline](src/screens/CloudFlare.png)

| Part | Built with |
|---|---|
| UI | React 19, React Router, Vite and CSS tokens; route-level lazy loading and on-demand chat |
| API and assets | Hono Worker under `/api`; Workers Assets serves the built SPA from `dist/` on the same origin |
| Database | D1/SQLite holds seeded and user-created content, FSRS-7 state, exams, learning progress, notes, chat and settings |
| AI | Server-side Gemini, Groq, OpenRouter and Workers AI adapters; configured providers are tried in order, with bounded retry/fallback |
| Browser requests | Bounded in-memory GET cache and in-flight deduplication; writes and authentication changes invalidate it |
| Content | YAML/Markdown sources → Node validators/seed → D1; concept references connect reusable material |
| Optional tools | Rust read-only content audit; Python verification, screenshot and backup scripts |
| Backup | Opt-in weekly GitHub Action → private Hugging Face dataset, using the app's JSON export |

Chat retrieves personal sources through keyword search (plus optional semantic search) and learning resources through keywords and approved concept links, then includes recent conversation history and a stored summary. The app is a single-learner workspace protected by `APP_TOKEN`. AI availability and cost depend on the selected provider/model and account; the current fallback does not enforce a free-only budget. See [architecture](docs/ARCHITECTURE.md), [feature flows](docs/FEATURE_FLOWS.md) and [performance changes](docs/performance.md).

The **personal knowledge inbox** at `/knowledge` accepts notes and Markdown/text files without editing the repository or choosing a track. **Import from URL** downloads public HTML/text from configured trusted HTTPS hosts through a background Queue, then asks you to review the extracted draft before it becomes searchable. The inbox keeps source revisions, detects identical bodies, and indexes current text with SQLite FTS5. Optional **semantic search**, off until explicit cloud consent, adds multilingual embeddings and Vectorize retrieval with keyword fallback. Approved concept links connect personal sources with lessons, library articles, cards and questions. The read-only learning agent searches these sources and reads learning progress or review recommendations before answering with references and a visible tool trace. Suggestions remain drafts; they do not change cards, grades, or study plans. Ordinary chat can also retrieve personal sources; local agent mode uses keyword retrieval without cloud embeddings. [Setup, local LLM mode, and current limits](docs/second-brain.md).

## Run locally

Requires **Node 24+** and npm. Rust is optional; Python is needed for the Python checks, screenshot capture and backup scripts.

```bash
npm ci
cp .dev.vars.example .dev.vars        # set APP_TOKEN; optionally GEMINI_API_KEY / GROQ_API_KEY
npm run db:migrate:local
npm run seed:local
npm run dev                           # API on :8787 + Vite dev server
```

Open the URL Vite prints and sign in with the `APP_TOKEN` from `.dev.vars`.
Local mode has no Workers AI (it needs a Cloudflare login); AI works if a Gemini, Groq or OpenRouter key is set.
`npm run dev:remote-ai` starts Wrangler with the default config and AI binding. It requires a Cloudflare login, built assets and an initialized local D1 for that config; it is separate from the offline `--env local` setup. See [local environments](docs/ARCHITECTURE.md#local-environments).

Checks: `npm run validate`, `npm run content:check`, `npm run typecheck`, `python tests/question-retirement.py`, `npm run build`. Cache/SQL regression checks: `npm run test:performance`.

## Deploy to Cloudflare

1. `npx wrangler login`
2. `npx wrangler d1 create learning_os` and copy the `database_id` into `wrangler.jsonc` (the top-level `d1_databases` entry).
3. `npx wrangler secret put APP_TOKEN` — a long random string; it is the password to the app.
4. `npm run build && npm run deploy:full` (applies migrations, loads content, deploys the Worker).

**Continuous deployment:** add the repository secrets `CLOUDFLARE_API_TOKEN` (permissions: Workers Scripts Edit + D1 Edit) and `CLOUDFLARE_ACCOUNT_ID`.
On every push to `main`, [deploy.yml](.github/workflows/deploy.yml) validates content, typechecks and builds; the deploy job then migrates D1 and deploys **without seeding content**. Full content seeds require an explicit command or manual workflow input `seed_content=true`, after reviewing content and quota. The Data & AI Roadmap is published only with `seed_roadmap=true` ([steps](docs/data-ai-roadmap-operator.md#chosen-publish-route)). See [D1 quota controls and recovery](docs/d1-resilience.md) for emergency read-only/background-pause switches and capacity options.
Without `CLOUDFLARE_API_TOKEN` the deploy job is skipped and only the checks run.

Cloudflare Access can add an outer access layer. The current Worker still requires `APP_TOKEN`; Access does not replace that check or add separate learner accounts in this code.

### AI provider keys
Open **Cài đặt** (Settings), configure a supported provider's key/model and press **Kiểm tra** (Test). Provider signup links are available there. Workers AI uses the Worker binding rather than a provider key entered in the browser.
Keys are encrypted with AES-GCM (key derived from `APP_TOKEN`) before storage in D1. Settings returns hints, not key values. The app's JSON export and Hugging Face backup omit `ai_key_*` rows. Full D1 SQL exports include database state, including encrypted key rows.
Changing `APP_TOKEN` makes stored keys unreadable; enter them again.
Keys can also be set with `wrangler secret put GEMINI_API_KEY`; a key entered in the app takes precedence.

### AI models
Set in `vars` in `wrangler.jsonc` or per provider in Settings: `GEMINI_MODEL` (default `gemini-flash-latest`), `GROQ_MODEL` (`openai/gpt-oss-120b`),
`WORKERS_AI_MODEL` (`@cf/google/gemma-4-26b-a4b-it`), and the try order `AI_PROVIDERS`.
Free models are renamed and retired often. When AI calls fail, check `GET /api/ai/status`, the Settings test button, or `npx wrangler ai models list`.

### Backup to Hugging Face (optional)
Set the repository variable `BACKUP_ENABLED=true` and the secrets `APP_URL`, `APP_TOKEN`, `HF_TOKEN` (write access) and `HF_DATASET` (e.g. `your-name/learning-os-backup`).
[backup.yml](.github/workflows/backup.yml) runs every Monday at 03:00 Vietnam time, creates the dataset as **private** if it doesn't exist, and refuses to upload if the dataset is public.
Restore by posting the JSON file to `POST /api/import` on an app connected to a **new, empty** D1 database with all migrations applied and no seed. The import is all or nothing and refuses a database that already has data. To undo a bad change in the live database, use [D1 Time Travel](https://developers.cloudflare.com/d1/reference/time-travel/) instead. Backups made before practice answers were included list them under `missing_tables` in the response.

## Adding content
Write YAML and Markdown under `content/tracks/<track>/` (decks, questions, path, library, learn and month plans), with shared concepts under `content/concepts/`. Run `npm run validate` and `npm run content:check`, then test locally with `npm run seed:local`.
Cards, questions and articles you, the AI or an upload add in the app live in D1 and are not overwritten when content is reloaded.
To add content without Git, use the **Nhập nội dung** page in the app.

Publication is selective: a local worktree may include unreleased material and QA artifacts. Review content-derived IDs, question option/answer compatibility and retirement mappings before publishing. A push to `main` runs checks, migrations and deployment when Cloudflare credentials are configured; content seeding is a separate explicit action. [Release records](docs/releases/) document the published batches.

The certification questions in this repo are original, written against the public exam outline; they are not real exam items.
Check the Databricks domain weights and pass mark against the current official exam guide.

## License
[MIT](LICENSE) for the code and content.
Fonts keep their own licenses (SIL Open Font License 1.1): Be Vietnam Pro is used as published through `@fontsource`;
"Vo Text" (IPA fallback) is a subset of SIL's Andika, renamed because "Andika" is a Reserved Font Name; LXGW WenKai Screen is used as published for web delivery. License texts for the self-hosted files are in [public/fonts/](public/fonts/).
