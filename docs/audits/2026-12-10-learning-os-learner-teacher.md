# Learning OS — learner/teacher QA and product audit

Date: 2026-12-10 (Asia/Saigon)
Baseline: `learning-os-ui-release-20261210`, commit `b3567b2`
Status: **desktop live reconnaissance complete; write flows and mobile QA pending**

## Evidence and limits

The browser connector reported `The browser access host is unavailable`, but after the user brought Chrome forward the Windows UI controller could inspect the authenticated [production website](https://learning-os.pescfc5.workers.dev/) and [ForumFlash tools page](https://www.forumflashstudy.com/cong-cu). All 15 requested Learning OS areas opened on the desktop window. The interactions exercised were quick search, import preview/discard, an existing test-result filter, and a new two-message Spark chat. The audit did **not** run a new exam, complete a lesson, rate a flashcard, persist an import, save a note, create a card/lesson from chat, inspect network/console traffic, or test mobile layout. No source revision was confirmed from production.

The live Spark QA thread titled `[QA audit 10/12/2026] Giải thích Apache Spark cho người mới…` remains in chat history. It is the only production record created by this audit. The pasted import draft was discarded; no import record was created.

The source baseline is a single-learner React SPA and Cloudflare Worker with one shared `APP_TOKEN` (`worker/index.ts`, `docs/ARCHITECTURE.md`). It may differ from the deployed revision. Existing screenshots in `docs/screenshots/` are dated 2026-12-05 and use intercepted demo APIs, so they are visual references, not proof of current production behavior.

Checks run against the baseline:

| Check | Result | Interpretation |
| --- | --- | --- |
| `npm.cmd run validate` | Pass; 10 tracks, 116 decks, 3,882 cards, 1,817 questions, 385 path lessons, 274 articles, 137 step lessons, 34 concepts | Content parses; educational quality and production behavior remain unverified. |
| `npm.cmd run test:brain` | 66/66 pass | Existing Worker/SQLite tests cover retrieval, graph, content admission, quotas, assessment gates and several chat prompt rules. |
| `npm.cmd run typecheck` | Could not start: `tsc` absent from the linked `node_modules/.bin` | Environment/setup limitation, not a TypeScript failure. |
| Automated browser UI tests | Not run: Python `playwright` module absent | Manual desktop interaction was possible; responsive layout and console/network assertions remain untested. |

## Coverage of requested areas

“Opened” means the production screen loaded and its primary controls were visible. It does **not** mean its write flow passed QA.

| Area | Source evidence | Live result |
| --- | --- | --- |
| Hôm nay | `src/screens/Today.tsx`, `worker/plan.ts`: due cards, next lesson, weak-domain test, defer/skip controls | Opened; 46-minute plan with 30 due + 20 new cards, lesson and test. Actions not run. |
| Lộ trình | `src/screens/Tracks.tsx`, `worker/plan.ts`: chapters and lesson status | Opened; track cards and progress visible. Completion not changed. |
| Bài học | `src/screens/Learn.tsx`, `worker/learn.ts`: steps, checklist, quiz, progress | Opened `star-schema-grain`; seven steps, diagram and checklist visible. Quiz/completion not run. |
| Thư viện | `src/screens/Library.tsx`, `worker/library.ts`: articles and search | Opened; track/category filters and search visible. |
| Kho kiến thức | `src/screens/Knowledge.tsx`, `worker/knowledge.ts`: source versions, search, AI use after review | Opened; one source marked “Cần kiểm duyệt”, semantic search off, linked review suggestions visible. |
| 5 từ mới | `src/screens/Words.tsx`, `worker/words.ts`: five-word session | Opened; due/new words, IPA, pronunciation and examples visible. Quiz not run. |
| Hỏi AI | `src/screens/Chat.tsx`, `worker/chat.ts`: threads, feedback, save as card/lesson | Two-message QA thread completed; see live finding below. Save as card/lesson not run. |
| Ghi chú | `src/screens/Notes.tsx`, `worker/plan.ts`: create/edit and lesson association | Opened; one existing note and create/search/filter controls visible. No note saved. |
| Ôn tập | `src/screens/Review.tsx`, `worker/srs.ts`: four ratings and FSRS scheduling | Opened; queue of 50 cards and flip control visible. No rating submitted. |
| Bài ngắn / thi thử | `src/screens/Tests.tsx`, `src/screens/Exam.tsx`, `worker/exam.ts`: grading and results | Opened; an existing 4/10 result showed explanations and six wrong-answer cards. “Only wrong” filter worked. No new exam run. |
| Nhìn lại | `src/screens/Week.tsx`, `worker/plan.ts`: activity totals and reflection | Opened; 3 sessions, 5h10, 40 answers and reflection inputs visible. No reflection saved. |
| Khái niệm | `src/screens/Concepts.tsx`, `worker/concepts.ts`: concept links and related content | Opened; concept catalog visible. Mastery status absent. |
| Nhập nội dung | `src/screens/Uploads.tsx`, `worker/uploads.ts`: preview, import and errors | Previewed pasted CSV header; auto-detected as TXT article. Draft discarded; no commit. |
| Cài đặt | `src/screens/Settings.tsx`: provider and personal settings | Opened; study rhythm, AI provider and storage controls visible. No settings changed. |
| Tìm nhanh | `src/components/Palette.tsx`: navigation/search dialog | Opened and searched “Spark”; results appeared across article, course and lesson types. |

Cross-page flow **AI → lesson/card → review → test → concept mastery** is partly implemented, but has not been run end to end. A teacher login, roster, assignment, rubric or cohort analytics route is absent from `src/App.tsx`; the shared token has no per-learner identity.

## Prioritized findings

Findings below distinguish source-supported gaps from observed live behavior. Severity expresses learner impact; there is no evidence for a P0 production defect.

### P1 — Lesson completion can overstate understanding

- **Page/feature:** Step lessons and progress.
- **Evidence:** `src/screens/Learn.tsx` computes a quiz percentage and saves `done: true` after all questions have an answer. `worker/learn.ts` persists `done` and `quiz_score` without a minimum score requirement; `migrations/0005_learn.sql` stores only the latest percentage and completion flag.
- **Actual from source:** A completed lesson can retain a low quiz score. The UI marks it “Đã học”.
- **Expected:** Completion and demonstrated mastery should be distinguishable. A low score should surface a review action and avoid implying competence.
- **Proposed change:** Keep completion as activity progress; add a separate mastery outcome driven by assessment evidence and show the next remediation step.
- **Acceptance:** A learner can finish at a low score, sees a clear “needs practice” state, and a later successful assessment updates mastery without erasing the earlier result.

### P1 — No per-concept mastery or diagnosis loop

- **Page/feature:** Khái niệm, Hôm nay, Nhìn lại.
- **Evidence:** `migrations/0008_concepts.sql` defines a concept/content graph but no learner mastery state. `worker/learning.ts` recommends linked resources for hard/forgotten cards and wrong answers; `worker/plan.ts` chooses a short test by weakest **domain**, not individual concept.
- **Actual from source:** Related content can be found, but the app cannot show an evidence-backed “known / uncertain / missing” state per concept or consistently feed that state into the plan.
- **Expected:** Assessment and review results update a concept-level signal with evidence and uncertainty; the daily plan can prioritize a specific gap.
- **Proposed change:** Record concept-level evidence from graded questions and reviews, expose diagnosis with source links, and use it to suggest practice. Treat mere AI conversation or content viewing as weak evidence.
- **Acceptance:** A wrong answer changes the linked concept’s diagnosis and recommends practice; a later correct application task can improve it; unrelated concepts remain unchanged.

### P1 — Tutor does not run an explicit understanding check

- **Page/feature:** Hỏi AI.
- **Steps reproduced live:** Create a new chat; send `[QA audit 10/12/2026] Giải thích Apache Spark cho người mới học Data Engineering.`; then send `Còn gì nữa không về Spark? Tôi muốn biết mình đã học phần nào và còn thiếu phần nào.`
- **Evidence:** The second response did stay on Spark and grouped “Bạn đã nắm” versus “Còn thiếu”. However, the learner had not answered a single assessment question. `worker/chat.ts` preserves the follow-up referent but has no persistent coverage or graded learner response state.
- **Actual:** The Tutor presented topics it had **explained** as topics the learner had **mastered**. It offered a choice between two next topics, but no application check. The answer also contained mixed-language/typo artifacts (`深入`, `join strategi`, `phân phối`).
- **Expected:** When a learner asks for the rest of a topic such as Spark, the tutor can show covered/missing areas, ask one application question and use the answer to guide the next step.
- **Proposed change:** Add an opt-in guided study mode that produces a topic outline and short application checks; show what is inferred versus assessed.
- **Acceptance:** The Spark follow-up stays on Spark, presents a coherent map, asks a question requiring reasoning, and does not mark mastery solely from the assistant’s own explanation.

### P2 — Pasted CSV is classified as a TXT article

- **Page/feature:** Nhập nội dung → paste and preview.
- **Steps reproduced live:** Paste `front,back` followed by `QA audit question,` into “Hoặc dán văn bản” with type detection left on automatic.
- **Actual:** The preview said “Bài đọc từ file TXT”, found one item and showed an “Nhập 1 mục” action (disabled until a track is chosen). It did not flag the missing `back` field as a card error.
- **Expected:** Recognize the CSV header and validate required card fields, or explicitly ask the learner to choose content type before showing an article preview.
- **Root cause supported by source:** `src/screens/Uploads.tsx` sends pasted content with the fallback filename `dán-văn-bản.txt`; `worker/uploads.ts` detects the format from that extension and maps TXT to an article. It does not inspect the CSV header when the paste has no filename.
- **Acceptance:** Pasting `front,back` rows opens a card preview; an empty `back` produces a field-level error and cannot be imported as a card. A genuine prose passage still previews as an article.

### P2 — Teacher workflow requires a separate product model

- **Page/feature:** Teacher experience.
- **Evidence:** `worker/index.ts` authenticates all app API routes with one `APP_TOKEN`; `docs/ARCHITECTURE.md` describes a single learner. `src/App.tsx` has no teacher workspace route.
- **Actual from source:** Individual learner identity, class assignment and per-learner analytics are unavailable.
- **Expected:** If teachers are a target audience, they need distinct identities, scoped content and consent-aware learner data before dashboards or feedback tools.
- **Proposed change:** Validate demand for teacher workflows first; then design accounts/roles and data ownership before adding Teacher Workspace UI.
- **Acceptance:** A teacher sees only assigned learners and can assign/assess work; a learner cannot access another learner’s records. This is a future feature criterion, not a current regression.

### P2 — Concept coverage is uneven

- **Page/feature:** Knowledge graph and adaptive recommendations.
- **Evidence:** `npm.cmd run validate` reports 34 concepts and 748 content items without concept annotation. The report includes examples across data-engineering decks, lessons and questions.
- **Actual from source:** Recommendations based on explicit concept links cannot fully cover unannotated material.
- **Expected:** High-priority learning objectives and assessment items have reviewed concept links.
- **Proposed change:** Prioritize annotation of questions and core lessons by track, with human review of AI suggestions.
- **Acceptance:** A published coverage report shows annotation by track/content type, and representative wrong answers find the correct related concept and practice.

## ForumFlash comparison — verified tools

The [ForumFlash `/cong-cu` page](https://www.forumflashstudy.com/cong-cu) lists four tools. The tool pages were inspected without signing in, so actual AI grading quality and vocabulary results remain unverified. The [homepage](https://www.forumflashstudy.com/) also describes graded grammar, CEFR/IELTS vocabulary and XP progression; those are separate from the tools inventory.

| Observed idea | Learning OS baseline | Recommendation |
| --- | --- | --- |
| Writing Task 2 grader: prompt + essay, four criteria, correction, vocabulary and rewrite; 15/month | Essay grading exists in exams, but no dedicated Task 2 revision workflow was found | **P1 candidate:** design a rubric-based Writing practice flow with criterion evidence, edits and resubmission. Keep AI band explicitly approximate. |
| Writing Task 1 grader: prompt + chart image + essay, chart-number comparison; 15/month | Text essay grading exists; no chart-image comparison flow was found | **P2 candidate:** add only if IELTS Writing is a priority; require image handling, source comparison and explicit uncertainty. |
| Vocabulary lookup: IELTS Task 1/2/Speaking usage, common mistakes, examples and pronunciation; 20/day | Five-word sessions have examples, IPA, audio and some collocations/synonyms; no ad hoc lookup screen was found | **P1 product candidate:** connect lookup to the existing word/deck model and let the learner save a reviewed card. |
| Interactive 44-sound British IPA chart: mouth/tongue/airflow animation, audio, speed control and video | Learning OS shows IPA/audio in word cards and language content; no interactive articulation chart was found | **P2 candidate:** add a focused pronunciation reference and practice entry from words, not a parallel vocabulary store. |
| Graded practice by difficulty / proficiency | Questions have a `difficulty` field, scoped tests and language tracks | Improve discoverability only after usability testing of the existing paths. |
| XP/tree progression | Progress and weekly activity exist; no equivalent growth visualization found | **P3 candidate:** evaluate whether it supports return practice without rewarding superficial completion. |

The Task 2 page shows a 250-word minimum, four equally weighted criteria and an explicit “AI estimate for practice” caveat. The Task 1 page shows a 150-word minimum, chart upload and a claim that the image is not retained. The vocabulary lookup requires sign-in; the IPA chart was interactive in the unauthenticated view and selecting `/iː/` showed an articulation graphic, playback, speed controls, examples and a video link.

## Feature gap decision matrix

The follow-up ForumFlash analysis proposed P0/P1/P2 as **investment priorities**, not bug severity. The status below uses the inspected Learning OS source baseline and desktop production screens. “Partial” means there is an existing foundation to extend; “not found” does not prove a hidden production feature is absent.

| ForumFlash reference | Learning OS status and evidence | Decision |
| --- | --- | --- |
| IELTS Writing Task 1/2 grader | **Partial.** The IELTS track has Writing Task 2 content, exam essays and AI grading (`content/tracks/en/track.yaml`, `worker/exam.ts`). A dedicated four-criterion revision history and Task 1 chart-image workflow were not found. | **P1 product candidate:** build a Writing Coach on the existing exam/essay model, with criterion evidence, draft comparison and retry. Consider chart upload separately after validating IELTS demand and image handling. |
| Contextual vocabulary lookup | **Partial.** Five-word sessions already expose IPA, audio, examples and some collocations/synonyms (`src/screens/Words.tsx`). An ad hoc IELTS-context lookup and save-to-reviewed-card flow were not found. | **P1 product candidate:** add lookup within the current card/deck system; save only after the learner reviews the generated meaning and example. |
| CEFR A1–C2 learning path | **Partial.** The English/IELTS track has B1 and B2 checkpoints with scoped assessments (`content/tracks/en/path.yaml`, `src/components/AssessmentPicker.tsx`). An end-to-end A1–C2 path and placement assessment were not verified. | **P1 discovery:** map existing content to CEFR objectives and identify actual level gaps before writing new lessons. Do not present IELTS band as equivalent to CEFR level. |
| Adaptive Grammar Quiz (easy/medium/hard) | **Partial.** Grammar is an exam domain, questions store difficulty, and scoped checkpoint forms mix levels (`worker/exam.ts`, `content/tracks/en/path.yaml`). The general test UI offers short/long modes, not a learner-facing three-level grammar selector; automatic difficulty adaptation was not verified. | **P2 candidate:** first expose existing level/domain filters where helpful; use outcome data to choose the next quiz only after concept diagnosis is reliable. |
| Interactive IPA trainer | **Not found as a dedicated trainer.** Word cards already have IPA and audio; no articulation chart/practice screen was found. | **P2 candidate:** link an IPA reference and listening/production practice from existing words. |
| XP, tree and streak | **Not found.** Track progress and weekly activity exist; no XP/tree/streak model was found. | **P3 experiment:** measure whether a light progress visualization improves return practice; reward spaced review and demonstrated skill rather than clicks or lesson completion. |
| Topic vocabulary flashcards | **Mostly present.** The repository includes language decks and the live app has five-word and spaced-review flows. Topic coverage and retrieval quality were not audited. | **P2 content work:** audit IELTS topic coverage and improve discovery within existing decks. Avoid a parallel flashcard library. |
| Accessibility and personalization | **Partial.** System/light/dark themes and study-session settings exist (`src/screens/Settings.tsx`); no in-app font-size or interface-language control was found. Keyboard and screen-reader behavior remains untested. | **P2 QA then design:** test accessibility first, then add controls that solve observed barriers. |

The proposed “daily goal” also needs precise framing: Learning OS already has exam-date goals, a generated daily plan and configurable session duration, but no explicit daily target/streak contract was verified. The proposed “wrong answer → review” loop is partly implemented: `worker/exam.ts` creates flashcards for incorrect objective answers in the `Lỗi sai` deck; scheduling and effect after later review were not tested live. These are integration and effectiveness questions, not missing-feature claims.

Suggested sequence: (1) fix completion-versus-mastery language and strengthen concept evidence; (2) connect existing errors, cards and plans and add contextual lookup; (3) pilot rubric-based Writing revision; (4) expand CEFR coverage from mapped gaps; (5) test pronunciation and engagement additions. Teacher tools require identity and data ownership first. ForumFlash's reported guest limits, sign-in message and AI scoring quality were not reproduced in this audit and should not be treated as verified defects.

## Live audit completion checklist

1. Exercise the remaining write flows on an isolated test identity or agreed disposable dataset: save a note, create a card/lesson from chat, rate cards, complete a lesson and submit a new exam. Verify persistence after reload and recommendations; record all created IDs.
2. Inspect mobile widths, keyboard navigation, empty/error states and network/console failures. The current Windows browser controller cannot set a reliable mobile viewport or capture browser diagnostics.
3. Confirm the production revision, rerun typecheck with complete dependencies, and check whether the pasted-CSV detection and learner mastery gaps remain in that revision.
4. Verify Teacher capabilities only if a separate teacher identity or workspace is introduced; the current product has a shared learner token and no teacher route.

## Implementation follow-up in this checkout

After the audit, the first learner-loop increment was implemented locally:

- Step lessons now show a separate low-quiz “needs practice” message and a direct retry action. The lesson remains completed as activity progress; the UI does not call this mastery.
- Today shows progress against a daily focused-study minute target based on completed focus sessions and the existing session-duration setting.
- Concept pages, track concepts and Today now show a diagnosis derived from submitted objective answers and reviews with direct concept links. Two different correctly answered questions since the latest error are required for the strongest signal. Viewing content or receiving an AI explanation gives no mastery evidence. Unannotated content remains outside this signal.
- The five-word screen has an optional context-aware AI lookup for English, German, French and Mandarin. English keeps IELTS Writing/Speaking contexts; the other tracks use conversation, writing and course-level exam contexts (Goethe A1–A2, French A1–B2, HSK 1–2). It returns a reviewable draft and only creates a card when the learner explicitly saves it. Chinese entries can retain pinyin and Hán Việt. The existing deck/review model is reused.
- Short grammar quizzes can target one of three question difficulty values without substituting another level when no questions are available.
- Pasted card CSV/TSV with a recognized `front,back` header is previewed as cards, and an entirely invalid set is rejected.
- The tutor prompt now asks for a topic map and an application check on broad follow-ups, and explicitly distinguishes what it explained from what the learner demonstrated. This is a prompt improvement, not a verified guarantee of model behavior.

This is a local implementation, not a production deployment. It does not deliver a full CEFR A1–C2 curriculum, an IELTS Writing Coach with revision history, an IPA trainer, gamification or a Teacher Workspace. Those require separate product/content work. Typecheck, build, content validation, 70 existing/extended brain tests and two concept-evidence tests passed after these changes; live regression testing against a deployed revision remains pending.

### Language expansion principle

ForumFlash's English tools are a reference pattern, not the curriculum for every language. The shared workflow should be **lookup → practice → feedback → scheduled review**, while prompts, levels and assessment rubrics remain track-specific:

| Track | Existing goal | Context and pronunciation direction |
| --- | --- | --- |
| English | IELTS 7.0+ | IELTS Writing Task 1/2 and Speaking; IPA and collocations. |
| German | Goethe A1–A2 | Everyday conversation, short messages/letters and Goethe-level practice; IPA plus article, plural and case usage. |
| French | A1–B2 | Conversation, written expression and level practice; IPA plus gender and agreement. |
| Mandarin | HSK 1–2 | Everyday speech, short written sentences and HSK-level practice; pinyin with tone marks, simplified characters and Hán Việt where meaningful. |

The new lookup and grammar-level controls support all four tracks. Future writing feedback needs a rubric for each track rather than an IELTS band applied to German, French or Mandarin. Pronunciation work should use IPA for alphabetic-language tracks and pinyin/tones for Mandarin. The AI outputs remain drafts for learner review; actual quality across these languages has not yet been tested live.
