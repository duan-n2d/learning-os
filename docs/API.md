# API — learning-os

All endpoints live under `/api` and speak JSON. Types are in [`shared/types.ts`](../shared/types.ts).
Every request except `/api/health` needs `Authorization: Bearer <APP_TOKEN>`; a wrong token returns `401 {error}`.
Errors are always `{ "error": "<message>" }` with a 4xx/5xx status. Messages are in Vietnamese (the app's UI language)
and say what happened and how to fix it.

## Today
| Method | Path | Returns |
|---|---|---|
| GET | `/today` | `Today`: tonight's plan built by the app (`plan`: review → lesson → test), total minutes, latest unfinished note, open session, nearest exam date, this week's totals |
| GET | `/auth/check` | `{ok: true}` — validates the token |

## Review (flashcards, FSRS)
| Method | Path | Returns |
|---|---|---|
| GET | `/review/queue?track=&deck=&limit=&extra_new=` | `{cards: ReviewCard[], due_total, new_left}`. `ReviewCard.preview[1..4]` = next due time (ms) for each rating |
| POST | `/review/:cardId` `{rating: 1..4, duration_ms}` | `{due, state, preview}`. If `due` is within 20 minutes, the client re-queues the card in the same session |
| POST | `/cards/:id/reset` | Makes the card new again |

Ratings 1..4 are shown as Quên mất / Nhớ lờ mờ / Nhớ ra / Thuộc rồi (Forgot / Vague / Recalled / Know it).

## Learning path
| Method | Path | Returns |
|---|---|---|
| GET | `/tracks` | `TrackSummary[]` (cards, due, new, question count) |
| GET | `/tracks/:id` | `TrackDetail`: decks, domains (questions, attempts, correct), last 10 tests |
| GET | `/tracks/:id/path` | `TrackPath`: chapters → lessons (status, note count), `current_lesson_id` (the bookmark) |
| GET | `/lessons/:id` | `Lesson` + `chapter_title`, `chapter_position` |
| PUT | `/lessons/:id/progress` `{status: todo\|learning\|mastered}` | |
| POST/PUT/DELETE | `/tracks`, `/tracks/:id` | Create, edit or delete a track (`exam` = blueprint) |

## Shared concepts
| Method | Path | Returns |
|---|---|---|
| GET | `/concepts?q=&kind=` | `ConceptSummary[]`, searchable by ID, title or summary, with optional assessment evidence |
| GET | `/concepts/:id` | `Concept` with graph edges, linked content and optional assessment evidence |
| GET | `/concepts/:id/content` | Content occurrences for the concept, grouped by type and track |

Concepts are seeded from `content/concepts/`; track-specific articles link to them through
Markdown front matter `concepts: [...]`.
Evidence is derived from submitted objective answers and directly linked card reviews. It is a study signal, not a proficiency certificate; content views and AI explanations do not count.

## Focus sessions
| Method | Path | Returns |
|---|---|---|
| POST | `/focus` `{lesson_id?, track_id?, minutes?}` | `FocusSession` (default length `settings.session_minutes`). Closes any open session. A `todo` lesson becomes `learning` |
| GET | `/focus/:id` | `FocusSession` with `lesson`, `note` (the session's quick note) and `server_now` for clock sync |
| POST | `/focus/:id/extend` `{minutes: 10}` | Adds time |
| POST | `/focus/:id/end` `{mastered?: boolean}` | Ends the session (`ended_early` is computed); `mastered` marks the lesson mastered |

End time = `started_at + (planned_min + extra_min) * 60000`.

## Notes
| Method | Path | Returns |
|---|---|---|
| GET | `/notes?track=&lesson=&q=` | `Note[]`, most recently edited first |
| GET | `/notes/:id` | `Note` |
| POST | `/notes` `{track_id?, lesson_id?, session_id?, kind: quick\|long, title, body}` | `Note` |
| PUT | `/notes/:id` `{title?, body?, kind?, lesson_id?, track_id?}` | `Note` (the client debounces autosave) |
| DELETE | `/notes/:id` | |

## Weekly review
| Method | Path | Returns |
|---|---|---|
| GET | `/week?start=YYYY-MM-DD` | `Week`: track × 7-day grid (minutes), week totals, reflection answers, `prev`/`next` |
| PUT | `/week/:monday` `{answers: {fast, stuck, next}}` | |

Weeks start on Monday in the learner's time zone (`TZ_OFFSET_MIN`, default UTC+7).

## Tests and mock exams
| Method | Path | Returns |
|---|---|---|
| POST | `/exams` `{track_id, mode: short\|long, count?, domain?, difficulty?}` | `{id}`; `difficulty` 1–3 filters only broad short tests, while scoped assessments retain their fixed question set |
| GET | `/exams/:id` | `Exam`. Answers are included only after submission (short tests: per graded question). `deadline` and `server_now` drive the timer |
| POST | `/exams/:id/check/:qid` `{response}` | Short test: grades one question now (`CheckResult`) |
| PUT | `/exams/:id/answers/:qid` `{response?, flagged?}` | Mock exam: saves an answer or a review flag |
| POST | `/exams/:id/submit` | Graded `Exam` with `result` (pct, passed, domains, mistakes_added) |
| POST | `/exams/:id/regrade/:qid` | Re-grades an essay |
| GET | `/exams?track=` | `ExamSummary[]` |

`response`: single = number; multi = array of numbers; text/essay = string.

## Cards, questions, goals, AI, settings
| Method | Path | Returns |
|---|---|---|
| GET/POST/PUT/DELETE | `/decks`, `/decks/:id`, `/cards`, `/cards/:id` | Manage decks and cards (`han_viet` for Chinese cards) |
| GET | `/tracks/:id/questions?domain=` | `BankQuestion[]` |
| POST/DELETE | `/questions`, `/questions/:id` | Add or retire a question (soft delete keeps history) |
| GET/POST/DELETE | `/goals`, `/goals/:id` `{track_id, title, target_date}` | `Goal[]` (with `days_left`) |
| POST | `/ai/cards` `{deck_id, topic, notes, count}` | AI writes cards (pass a note as `notes`) |
| POST | `/ai/questions` `{track_id, domain, count, difficulty, topic}` | AI writes questions |
| POST | `/ai/explain` `{card_id \| question_id + user_answer \| context, question?}` | `{text}` in Markdown |
| GET | `/ai/status` | `AiStatus`: providers in try order, model, key source, last 4 characters of the key |
| PUT | `/ai/providers/:id` `{api_key?, model?, clear_key?}` | Saves a key (AES-GCM encrypted in D1, never returned) or a model |
| POST | `/ai/providers/:id/test` | `AiTestResult`: one short test call |
| PUT | `/ai/order` `{order: string[]}` | Provider try order |
| GET/PUT | `/settings` | `Settings` (`new_per_day`, `session_minutes`, `theme`, `desired_retention`) |
| GET | `/export` | Full backup from one snapshot (AI keys and `ai_log` excluded) |
| POST | `/import` | Restores a backup into an **empty**, migrated database in one transaction. `{rows, missing_tables, semantic_reset}`; semantic search comes back switched off and needs turning on again; `409` and no writes if any table already has rows |

## Library (reading articles)
| Method | Path | Returns |
|---|---|---|
| GET | `/library?q=` | `ArticleSummary[]` grouped by the client; `q` searches title, summary and body |
| GET | `/library/:track/:slug` | `Article` with Markdown `body`, `prev`/`next` in the same category |
| PUT | `/library/:track/:slug/read` `{read: boolean}` | Marks an article read or unread |
| POST | `/library` `{track_id, title, body, category?, summary?, level?, tags?}` | Creates an article written in the app (`source: user`) |
| PUT/DELETE | `/library/:track/:slug` | Edit or delete. Only for `upload` and `user` articles; `seed` articles come from `content/` |

## Uploads (your own files)
The browser reads the file and posts its text; nothing is stored as a file. Every row added by one upload carries its import id.

| Method | Path | Returns |
|---|---|---|
| POST | `/uploads/preview` `{filename, content, kind?, track_id?, deck_id?, new_deck?, domain?}` | `UploadPreview`: detected kind, counts, duplicates, warnings, errors, sample rows |
| POST | `/uploads` (same body) | `{id, kind, counts}`. Cards, questions or one article are added; duplicates of existing fronts or stems are skipped |
| GET | `/uploads` | `ImportRecord[]`, newest first |
| DELETE | `/uploads/:id` | Removes everything that upload added (questions are retired, not erased, to keep exam history) |

Formats: CSV/TSV (cards), YAML/JSON (cards or questions, same shape as `content/`), Markdown/TXT (article). Pasted text with a recognizable card header is treated as CSV/TSV. Limit 1 MB per upload.

## Words (5 at a time)

- `GET /words?n=5&track=` returns `{ words, due_total, new_total, reviewed_today, track, tracks }`. Cards that are due come first (random among them), then new cards from the first 60 unstudied cards of the course. Without `track`, one language course is picked at random so a batch stays in one language. Grammar and sentence-pattern decks are left out.
- `POST /words/enrich` `{ ids: string[] }` (max 8) asks the AI for part of speech, a short English definition, collocations, synonyms, antonyms, word family, one more example and a memory hint, and stores it in `cards.extra` (JSON).
- `POST /words/lookup` `{ track_id, term, context }` returns a reviewable AI draft with usage, common misuse and an existing-card pointer; it does not create a card. All language courses support `daily` and `speaking`; English adds IELTS `writing1`/`writing2`, while German, French, Chinese and other non-English courses offer `writing`/`exam` contexts suited to their course level.
- `POST /words` `{ track_id, front, back?, reading?, han_viet?, example?, extra? }` adds a word to the course's "Từ của tôi" deck. Without `back`, the AI fills meaning, IPA/pinyin, example and the extras; Chinese can also supply Hán Việt. Supplied extras are sanitized.
- Remembered / not remembered uses the normal `POST /review/:cardId` with rating 3 / 1, so the FSRS schedule is shared with the Ôn tập screen.
- Seed card files may carry an `extra:` object with the same keys.
