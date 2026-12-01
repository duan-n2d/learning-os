# learning-os

**English** · [Tiếng Việt](README.vi.md)

A personal study desk on the web. Open it in the evening and it tells you what to review, what to learn next, and how long it will take.
Built for learning languages (English, French, Chinese), data engineering, and preparing for the Databricks certification:

- **Today** — a standard app shell (sidebar, main column, side rail). The app plans tonight's session (due flashcards → next lesson on your path → a short test on your weakest exam domain) and estimates the minutes.
- **Focus session** — one 25-minute block with the lesson guide, links to the material, and an auto-saving scratch note.
- **Learning path** — chapters and lessons per track, marked as in progress or mastered.
- **Notes** — long-form notes linked to lessons; turn a note into flashcards with AI.
- **Review** — flashcards scheduled with FSRS-7, read aloud, Chinese characters in a 田 practice grid, pinyin, IPA and Sino-Vietnamese readings.
- **Short tests** (graded per question) and **timed mock exams** weighted by the exam blueprint; wrong answers become flashcards; AI grades written answers.
- **Library** — reading articles (grammar guides, concept explainers, exam strategy) in Markdown, searchable, with a table of contents, read/unread tracking and "make flashcards from this article" with AI. The data-engineering articles are synced from [learning-data-platform](https://github.com/duan-n2d/learning-data-platform) with `node scripts/sync-knowledge.mjs`.
- **Import** — upload your own CSV/YAML/JSON/Markdown or paste text; preview first, then import. Each upload can be removed as a unit.
- **Tests** — one page to start a short test or a mock exam for any track.
- **Weekly review** — a timetable of minutes per subject plus three reflection questions. No streaks, no badges.

The app's interface is in Vietnamese; the code, docs and content format are in English.

Plan: [docs/PLAN.md](docs/PLAN.md) · Design: [docs/DESIGN.md](docs/DESIGN.md) · API: [docs/API.md](docs/API.md) · Writing content: [content/README.md](content/README.md)

## Preview

![Learning OS overview](docs/screenshots/learning-os-overview.svg)

## Architecture (free tiers only)

| Part | Built with |
|---|---|
| UI | React 19 + Vite, plain CSS with design tokens |
| API | Cloudflare Worker (Hono), which also serves the static app |
| Database | Cloudflare D1 (SQLite) |
| AI | Gemini / Groq / OpenRouter free tiers when a key is set → Cloudflare Workers AI (no key needed); falls back to the next provider on error |
| Backup | Weekly GitHub Action → private Hugging Face dataset |

## Run locally

Requires Node 22+.

```bash
npm install
cp .dev.vars.example .dev.vars        # set APP_TOKEN; optionally GEMINI_API_KEY / GROQ_API_KEY
npm run db:migrate:local
npm run seed:local
npm run dev                           # API on :8787 + Vite dev server
```

Open the URL Vite prints and sign in with the `APP_TOKEN` from `.dev.vars`.
Local mode has no Workers AI (it needs a Cloudflare login); AI works if a Gemini, Groq or OpenRouter key is set.
To try Workers AI locally: `npx wrangler login`, then `npm run dev:remote-ai`.

Checks: `npm run typecheck`, `npm run validate` (content YAML), `npm run build`.

## Deploy to Cloudflare

1. `npx wrangler login`
2. `npx wrangler d1 create learning_os` and copy the `database_id` into `wrangler.jsonc` (the top-level `d1_databases` entry).
3. `npx wrangler secret put APP_TOKEN` — a long random string; it is the password to the app.
4. `npm run build && npm run deploy:full` (applies migrations, loads content, deploys the Worker).

**Continuous deployment:** add the repository secrets `CLOUDFLARE_API_TOKEN` (permissions: Workers Scripts Edit + D1 Edit) and `CLOUDFLARE_ACCOUNT_ID`.
On every push to `main`, [deploy.yml](.github/workflows/deploy.yml) validates content, typechecks and builds; the deploy job then migrates D1, loads content and deploys.
Without `CLOUDFLARE_API_TOKEN` the deploy job is skipped and only the checks run.

To sign in with email instead of a token, put Cloudflare Access (free for up to 50 users) in front of the Worker's domain.

### Free AI keys
Easiest: open **Cài đặt** (Settings) in the app, paste a Gemini key (https://aistudio.google.com/apikey) or Groq key (https://console.groq.com/keys) and press **Kiểm tra** (Test).
Keys are encrypted with AES-GCM (key derived from `APP_TOKEN`) before they are stored in D1. They are never returned to the browser and are excluded from exports and backups.
Changing `APP_TOKEN` makes stored keys unreadable; enter them again.
Keys can also be set with `wrangler secret put GEMINI_API_KEY`; a key entered in the app takes precedence.

### AI models
Set in `vars` in `wrangler.jsonc` or per provider in Settings: `GEMINI_MODEL` (default `gemini-flash-latest`), `GROQ_MODEL` (`openai/gpt-oss-120b`),
`WORKERS_AI_MODEL` (`@cf/google/gemma-4-26b-a4b-it`), and the try order `AI_PROVIDERS`.
Free models are renamed and retired often. When AI calls fail, check `GET /api/ai/status`, the Settings test button, or `npx wrangler ai models list`.

### Backup to Hugging Face (optional)
Set the repository variable `BACKUP_ENABLED=true` and the secrets `APP_URL`, `APP_TOKEN`, `HF_TOKEN` (write access) and `HF_DATASET` (e.g. `your-name/learning-os-backup`).
[backup.yml](.github/workflows/backup.yml) runs every Monday at 03:00 Vietnam time, creates the dataset as **private** if it doesn't exist, and refuses to upload if the dataset is public.
Restore by posting the JSON file to `POST /api/import`.

## Adding content
Write YAML and Markdown under `content/tracks/<track>/` (decks, questions, path, library; see [content/README.md](content/README.md)), run `npm run validate`, then `npm run seed:local` or push to `main`.
Cards, questions and articles you, the AI or an upload add in the app live in D1 and are not overwritten when content is reloaded.
To add content without Git, use the **Nhập nội dung** page in the app.

The certification questions in this repo are original, written against the public exam outline; they are not real exam items.
Check the Databricks domain weights and pass mark against the current official exam guide.

## License
[MIT](LICENSE) for the code and content.
Fonts keep their own licenses (SIL Open Font License 1.1): Be Vietnam Pro is used as published through `@fontsource`;
"Vo Text" (IPA fallback) is a subset of SIL's Andika, renamed because "Andika" is a Reserved Font Name; LXGW WenKai Screen is used as published for web delivery. License texts for the self-hosted files are in [public/fonts/](public/fonts/).
