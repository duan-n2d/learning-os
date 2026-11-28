# Design brief — learning-os

Original brief written by the product owner. Blank fields have been filled in from the user's real context; any field that is an **assumption** is marked as such.

## Product brief
- **Product:** a "Learning OS", i.e. a personal operating system for learning: where the learner plans, studies with focus, takes notes, reviews and looks back on progress.
- **Primary user:** one person (the product owner). A working Vietnamese data engineer who studies after work, learning several things in parallel:
  English (target IELTS 7+), French (A1→A2, target DELF A2), Chinese (HSK 1–2, simplified characters), data engineering knowledge,
  and preparing for the Databricks Certified Data Engineer Associate certification.
- **Usage context (assumption):** laptop in the evening for 30–60 minutes; phone while commuting to review flashcards for a few minutes.
- **Core feeling (assumption):** quiet, focused, "my own study desk", not a work control panel
  (the user looks at data dashboards all day at work).
- **Real study content for sample data:** available in `content/tracks/` — IELTS academic vocabulary (with IPA), French A1 (with IPA),
  HSK 1–2 (Chinese characters + pinyin with tone marks + Vietnamese meaning + Sino-Vietnamese reading), data engineering concepts (CDC, SCD, Parquet, Spark shuffle…),
  Databricks exam questions by domain.
- **Technical constraints:** React 19 + Vite, plain CSS with CSS custom properties (no Tailwind). Dark mode required. Runs on Cloudflare Workers.
  Fonts self-hosted via npm (@fontsource) or Google Fonts. Must render correctly: Vietnamese with all diacritics, French, IPA symbols (ə æ ʃ ʒ ˈ ˌ ː…),
  simplified Chinese characters, pinyin with tone marks (ā á ǎ à ǖ ǘ ǚ ǜ).
- **Must keep:** there are no brand colours, fonts or logo. The brief does not prescribe a visual direction anywhere, so that freedom must not be
  spent on default choices.
- **UI language:** Vietnamese.

## Features already in / planned for the backend (see docs/PLAN.md)
- Spaced-repetition flashcards (FSRS) with 4 self-rating levels: Again / Hard / Good / Easy (needing Vietnamese names from the learner's point of view), showing the next review interval in advance; read aloud (TTS); keyboard shortcuts.
- Short tests (10 questions, immediate feedback) and long exams simulating the real exam (timer, results only on submission, scores by domain, flagging questions for review).
  Question types: single answer, multiple answers, fill-in, essay (AI-graded against a rubric).
- AI: generates cards, generates questions, explains why an answer is wrong, grades writing.
- Wrongly answered questions automatically become review cards.
- New screens from this brief, to be added in the backend: timed focus study sessions + quick notes; chapter–lesson learning path; long notes linked to lessons; weekly look-back (reflection).

## Inspiration: drawn from the world of studying itself
The identity must come from the materials, objects and language of studying, not from UI trends. Before designing, list 8–10
images/objects/habits characteristic of self-study (e.g. book margins with handwritten notes, flashcards, highlighters, tables of contents, timetables,
bookmarks, hourglasses, "vở ô li" (Vietnamese ruled school notebooks), chalkboards, a quiet library…). Pick 1–2 as the "core idea" for the whole system, explain why
they suit the user above, then let that idea drive colour, type, layout and motion.

## Ban list (signs of mass-produced AI UI)
Do not use the following unless the brief explicitly asks for it:
1. Warm cream background (~#F4F1EA) + high-contrast serif + terracotta/burnt-orange accent (~#D97757).
2. Near-black background + one neon accent (acid green, vermilion).
3. Newspaper-style layout: hairlines, radius = 0, dense text columns.
4. The "SaaS card" set: content chopped into identical rounded cards, the same border-radius at every level, the same pale grey shadow rgba(0,0,0,.1), decorative gradients.
5. "Template chrome": tracked ALL-CAPS labels above every heading; meta strings joined with middle dots (A · B · C); "WORD — phrase" labels; #0B0B0B/#111 instead of black; monospace fonts for small figure labels; "→" appended to buttons/links.
6. Highlighting a single word in a heading (italic/bold/a different colour for just one word).
7. Decorative 01/02/03 numbering when the content is not really a sequence.
8. Default hero: big number + small label + a few secondary metrics + gradient.
9. Fade-slide-up effects on every section, hover transitions on every card.
10. Cheap gamified progress dashboards: fire streaks, badges, confetti, percentage rings everywhere.
11. A default icon set sprinkled around for its own sake, emoji in the UI.

## Design principles
- Type is the product's personality. Use 1 or 2 font families; if 2, they must be clearly different. No reflex fonts (Inter, Roboto, Poppins).
  A clear type scale in the spirit of "The Elements of Typographic Style". Line length < 80 characters; a serif body gets slightly more line-height.
  Fonts must fully support Vietnamese diacritics.
- Visual structure is information: borders, rules, numbering and labels appear only when they encode real meaning.
- Hierarchy must be visible: different kinds of block (lesson, note, review card, goal) have different forms, not all the same card.
- Concentrate boldness in ONE place. One memorable element, everything around it quiet and disciplined. Before finalising, remove one "accessory".
- Motion: only one staged moment (e.g. when a focus session starts). Motion that responds to user actions
  (opening, collapsing, confirming) is fine, as long as it shows what just changed.
- Daily use, for long hours: prioritise readability, moderate density and few distractions over a first-time "wow".

## UI copy
- Write from the learner's point of view ("Ôn lại hôm nay" (Review today), not "Spaced repetition queue").
- Active voice, sentence case, no filler words, no marketing.
- Buttons say exactly what will happen ("Bắt đầu 25 phút" (Start 25 minutes), not "Tiếp tục" (Continue)). An action keeps the same name throughout the flow: "Lưu ghi chú" (Save note) → "Đã lưu ghi chú" (Note saved).
- Empty states are invitations to act. Errors say clearly what happened and how to fix it, without apologising and without vagueness.
- Use real study content, no lorem ipsum.

## Screen scope (in priority order)
1. Today: open it and know what to study, what to review, and for how long.
2. Focus study session: as few distractions as possible, with a timer and a place for quick notes.
3. Learning path/course: chapter–lesson structure, current position, what is mastered/not yet mastered.
4. Notes: comfortable long reading and writing, notes linked to lessons.
5. Review: flashcards, self-rating of recall.
6. Progress look-back: weekly reflection, not a competitive scoreboard.
(Added from the backend: taking short tests / long exams and viewing results.)
Every screen has all states: empty, loading, error, and "full" with real data.

## Required process
1. **Propose a direction:** audience, the product's core job, core idea. Two clearly different design directions, 3–4 sentences each.
2. **Token system for the chosen direction:** colour (4–6 colours with their own names tied to the core idea + hex + role, with a dark mode set); type (fonts, roles, size scale,
   weight, line-height, letter-spacing); space & shape (spacing scale, radius by hierarchy level, how borders/shadows are used);
   layout (1 sentence + ASCII wireframes for the Today and Session screens, where things are left/centre-aligned and why); 3–5 product-specific principles.
3. **Self-critique before coding:** for each part, ask "given a similar brief for another learning app, would I arrive at exactly this result?"
   If yes, it's a default: fix it and record what changed and why. Check against the ban list.
4. **Build** (only after the product owner approves): code to the revised plan; tokens, no hard-coded colours; mind selector specificity.
5. **Post-build self-critique:** 3 things that still look "like a template", and fix them; name the single memorable element.

## Minimum quality bar
Responsive down to 360px; clear keyboard focus; respects prefers-reduced-motion; WCAG AA contrast; touch targets ≥ 44px on mobile;
dark mode designed, not inverted.
