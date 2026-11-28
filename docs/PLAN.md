# learning-os — Plan

A personal web app for daily study: languages (English, French, Chinese), a tech stack (data engineering) and a certification (Databricks).
Spaced-repetition flashcards (FSRS), a learning path with 25-minute focus sessions, notes, short tests and timed mock exams,
AI that writes cards and questions and grades answers, and a weekly review. Everything runs on free tiers.

## 1. Architecture

```
Browser (React SPA)
   │  fetch /api/*  (Bearer token)
   ▼
Cloudflare Worker (Hono) ── also serves the SPA's static files
   ├── D1 (SQLite)          ← main database
   ├── Workers AI binding   ← free AI (10,000 neurons/day)
   └── fetch → Gemini / Groq / OpenRouter (free tiers, OpenAI-compatible)
GitHub Actions (weekly) → GET /api/export → private Hugging Face dataset (backup)
```

| Component | Choice | Free allowance (check Cloudflare's current pricing pages) |
|---|---|---|
| Hosting + API | Cloudflare Workers + Static Assets | 100,000 requests/day |
| Database | Cloudflare D1 | 5 GB, 5M rows read/day, 100k rows written/day |
| Default AI | Workers AI | 10,000 neurons/day |
| Extra AI | Gemini API, Groq, OpenRouter `:free` models | Per provider |
| Backup | Hugging Face dataset (private) | Free |
| CI/CD | GitHub Actions | Free for public repos |

**Why D1 rather than MongoDB Atlas or a Hugging Face dataset as the main store:**
D1 sits next to the Worker (no TCP driver, no connection string), has SQL for per-domain and per-day statistics,
and its free tier covers one learner for years. A Hugging Face dataset fits backup/export better than constant reads and writes.

## 2. Data model

| Table | Holds |
|---|---|
| `tracks` | A subject: `language` / `tech` / `cert`, with the mock-exam blueprint (domains + weights) |
| `decks`, `cards` | Flashcard decks and cards (front, back, example, IPA/pinyin, Sino-Vietnamese reading, tags) |
| `card_state` | FSRS state per card (`due`, `state`, full ts-fsrs JSON) |
| `review_log` | Every rating with duration — statistics, time estimates, future FSRS parameter fitting |
| `questions` | Question bank: `single`, `multi`, `text`, `essay`; by domain and difficulty |
| `exams`, `exam_answers` | Each test, answers, scores, AI feedback |
| `chapters`, `lessons`, `lesson_progress` | Learning path: lessons are a short guide + external links; todo / learning / mastered |
| `focus_sessions` | 25-minute sessions (planned, extended, ended early) |
| `notes` | Quick notes from sessions and long notes, optionally linked to a lesson |
| `weekly_reflections` | Answers to the three weekly questions |
| `goals` | Exam dates per track — used to prioritise tonight's plan |
| `ai_log` | Every AI call: provider, model, success or error |
| `settings` | New cards per day, session length, theme, AI keys (encrypted) and models |

## 3. Features

### Today
The app builds tonight's plan itself; the learner can postpone or skip a step:
1. **Review** — due cards plus today's new cards, with a time estimate from past review durations.
2. **Next lesson** — from the track with the nearest exam date, otherwise the track studied least recently.
3. **Short test** — 10 questions on the weakest domain (smoothed accuracy), skipped if that track was tested today.

It also shows the latest unfinished note, the nearest exam date, and one sentence about this week ("3 sessions, 2 h 10 min").
Streaks and activity heatmaps were removed deliberately (see [DESIGN.md](DESIGN.md)).

### Flashcards
- FSRS-7 (`ts-fsrs`), four self-ratings with the next interval shown on each button.
- Daily limit for new cards; due cards first; cards relearned within 20 minutes come back in the same session.
- Read aloud with the Web Speech API (en-US, fr-FR, zh-CN); IPA, pinyin, Sino-Vietnamese reading; hanzi in a 田 grid.
- Keyboard: Space flips, 1–4 rates. "Ask AI" explains a card.

### Tests
| | Short test | Mock exam |
|---|---|---|
| Questions | 10 (adjustable) | From the track blueprint (e.g. 45) |
| Time | Untimed | Countdown; auto-submits at zero |
| Feedback | After each question | Only after submitting |
| Selection | Past mistakes first, then unseen | Weighted by domain |
| Answers | — | Never sent to the browser before submission |
| Result | Score | Score, pass/fail, score per domain, review of every question |

- Types: single choice, multiple choice, fill-in (normalised match, then AI checks meaning), essay (AI grades against a rubric, out of 10).
- Wrong answers become flashcards in the track's "Câu làm sai" (mistakes) deck.
- Flag questions for review during mock exams.

### AI
| Task | Endpoint |
|---|---|
| Write flashcards from a topic or from notes | `POST /api/ai/cards` |
| Write exam-style questions by domain and difficulty | `POST /api/ai/questions` |
| Explain a card, a question, or why an answer was wrong | `POST /api/ai/explain` |
| Grade fill-in answers and essays | Called on submission |

Providers are tried in order (default `gemini,groq,openrouter,workers`); providers without a key are skipped and failures fall through to the next one.
Keys and models can be entered in the app's Settings; Workers AI needs no key.

## 4. Security
- Single learner: an `APP_TOKEN` Worker secret; the browser stores it and sends it as `Authorization: Bearer`.
- Cloudflare Access (free up to 50 users) can sit in front of the domain for email login.
- AI keys live only in Worker secrets or encrypted in D1; they never reach the browser and are excluded from exports.
- Certification questions are written from public exam outlines, never from leaked exam content.

## 5. Content
Source content is YAML in `content/` (see [content/README.md](../content/README.md)); `npm run seed:*` loads it into D1.
Cards and questions created by the learner or by AI live in D1 and are backed up through `/api/export`.

Starting tracks: `en` (IELTS 7.0+), `fr` (A1–A2, DELF A2), `zh` (HSK 1–2), `data-eng` (data engineering), `databricks-de` (certification).

## 6. Roadmap
| Stage | Scope | Status |
|---|---|---|
| M1 | Worker, D1 schema, auth, content loader | Done |
| M2 | FSRS flashcards, Today plan | Done |
| M3 | Short tests, timed mock exams, grading, per-domain results, mistakes → cards | Done |
| M4 | AI: write cards and questions, explain, grade; keys entered in the app | Done |
| M5 | Learning path, focus sessions, notes, weekly review | Done |
| M6 | Deploy (Cloudflare), CI (GitHub Actions), Hugging Face backup | Done |
| Later | Listening/speaking practice (Whisper on Workers AI), FSRS parameter fitting from `review_log`, offline PWA, study reminders | Not started |
