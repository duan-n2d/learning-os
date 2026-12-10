# Design — learning-os

The product UI is in Vietnamese; this document is in English. Labels are quoted in Vietnamese with a short gloss at first mention.

## History
The first version used a "vở ô li" (ruled school notebook) concept: a red margin line, margin captions, purple ink.
It had character but did not scale. Every new feature needed a new "page" metaphor, flashcards and tests looked like paper props, and wide screens wasted space.
It was replaced with a standard web application shell. The shell is deliberately conventional so that features can be added without redesigning.

## Research behind the product choices
Short list of what the literature says keeps people learning on a website, and what we took from it.

| Finding | Source | What the app does |
|---|---|---|
| Satisfaction and perceived usefulness mediate continuance intention | [Systematic review, 2025](https://www.informingscience.org/Publications/5614) | Every screen says what to do next and how long it takes |
| Autonomy and competence predict continuance in mobile language learning; relatedness does not | [Study, 2023](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10344694/) | The learner can reorder or skip tonight's plan; progress is shown per track. No social features |
| Assessment and autonomous motivation predict continuance in MOOCs | [Study, 2023](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9995597/) | Short tests with instant feedback; timed mock exams |
| Gamification helps learning outcomes more than motivation; long-term effects are unproven | [Meta-analysis, 2023](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10591086/) | No badges or points. Progress bars and a weekly activity chart only |
| Spacing and retrieval practice have the strongest evidence | [Review of six strategies](https://link.springer.com/article/10.1186/s41235-017-0087-y) | FSRS scheduling, wrong answers become cards, interleaved review |

## Layout
```
+-----------+------------------------------------+-------------+
| sidebar   | main column                        | rail        |
| grouped   | page title                         | stats       |
| nav       | tonight's plan: 3 cards            | week chart  |
|           | tracks: rows with progress + chip  | goal, notes |
| settings  |                                    |             |
+-----------+------------------------------------+-------------+
```
- **Sidebar** (left, 248px), grouped: Học (Hôm nay, Lộ trình, Bài học, Thư viện, 5 từ mới, Hỏi AI, Ghi chú, Ôn tập), Kiểm tra, Tổng kết and Bản đồ (Khái niệm, Nhập nội dung). Settings follows the navigation groups.
- **Main column:** the work in progress. **Rail** (300px): secondary information only; it is the one place that receives new side widgets.
- **Focus screens** (flashcard review, study session, exams) hide the sidebar and rail. A thin bar at the top shows elapsed time. One link leaves.
- **At 1100px and below:** the rail moves below the main column. **At 860px and below:** the sidebar becomes a bottom tab bar with six items (Hôm nay, Lộ trình, Thư viện, Ôn tập, Kiểm tra, Cài đặt).

## Tokens
All colours live in `src/styles/tokens.css`; nothing else hard-codes colours.

- **Workspace palette:** blue `#034694` for primary actions and current navigation, gold `#DBA111` for small highlights, red `#ED1C24` for destructive states, white surfaces, and gray `#D1D3D4` borders. The values live in `--brand-*` tokens.
- **Neutrals:** `--bg`, `--surface`, `--text`, `--text-2`, `--border`.
- **Status colours** only tell state: blue for done or ready, gold for warnings, and red for destructive or error states. Each has a `-wash` background.
- Dark mode is a designed palette, not an inversion.
- **Type:** Be Vietnam Pro (SIL OFL, via `@fontsource`, covers Vietnamese). Fallbacks: "Vo Text" for IPA symbols such as θ, and LXGW WenKai Screen for Chinese characters.
- **Shape:** 10px radius for controls, 16px for panels, with borders and surfaces defined by the component styles.
- **Components:** `Card`, `PageHeader`, `.chip` (state), `.bar` (progress), `.track-row` (list row), `.plan-card`, `.stat`.

## Rules we keep
- Copy is written from the learner's point of view; a button says exactly what it does.
- No streak fire, badges, confetti or percentage rings.
- Touch targets are at least 40px on desktop and 44px on mobile; keyboard focus is always visible; `prefers-reduced-motion` is respected.
