# Design — learning-os

Status: **Steps 1–3 (proposal, awaiting product owner approval).** No UI code written yet. Once approved, Step 4 implements exactly this document.

Note: the product UI is in Vietnamese. Vietnamese labels and copy are kept verbatim below, with a short English gloss at first mention.

---

## Step 1. Direction

### Audience and core job
- **One person:** a Vietnamese data engineer who looks at dashboards all day at work. In the evening they study for 30–60 minutes on a laptop, and review cards for a few minutes on their phone while commuting.
  They study five areas at once: IELTS 7+, French A1→A2 (DELF A2), Chinese HSK 1–2 (simplified characters), data engineering, and the Databricks DE Associate certification.
- **The product's core job:** open it and immediately know *what to study tonight, what to review, and how long it will take*. Then get out of the way while the learner does it, and keep a trace (notes, reflections) so next week goes better.
- **Not:** a control panel, a streak-keeping game, a place to compare scores.

### Objects and habits of self-study (10)
1. **"Vở ô li"** (Vietnamese ruled school notebook): slightly bluish white paper, ruled with a pale purple *ô li* grid (each large square divided into four small lines, used to teach handwriting), and one **red margin line** running down the left.
2. **Purple ink, fountain pen**: the ink colour of Vietnamese schoolchildren; the writing you produce yourself.
3. **The teacher's red pen**: marks in the margin, strikes through mistakes, writes the grade in the top corner.
4. **田字格 grid paper**: squares with a dashed cross inside, for practising Chinese characters.
5. **Ring-bound flashcards**: white card stock, word on the front, meaning on the back.
6. **Textbook table of contents**: chapters, lessons, page numbers, dot leaders.
7. **Timetable** taped above the desk: a weekday × subject grid.
8. **Bookmark**: a ribbon holding the page currently being studied.
9. **Carbon paper**: the dark blue-violet sheet slipped underneath to copy writing; the back side of the notebook page.
10. **Hourglass / desk timer**: time passing visibly, no need to read numbers.

### Core idea: **the ô li notebook with a red margin and purple ink**
- The **red margin** is the spine of every screen. In a notebook, the margin holds *dates, grades, the teacher's comments*: the "when" and the "assessment". The body of the page holds the "what".
  This app revolves around time (due cards, 25-minute sessions, exam dates, weeks), so the margin has real work to do.
- **Purple ink** is the learner's own writing: action buttons, answers, quick notes. Pre-existing content (words, example sentences, questions) is written in "graphite".
- **Carbon paper** for dark mode: the dark side of the notebook page is a blue-violet sheet of carbon paper, not a black background.

**Why it fits this person:** studying after work is "going back to school", and for a Vietnamese person the image of school is the ô li notebook, purple ink and the red pen, not a warm cream Moleskine.
Ink purple and margin red do not appear in the data tools the user looks at all day (blue, grey), so opening the app is a change of scene.
Two things directly serve someone learning three languages: the 田字格 grid for Chinese characters, and a "handwriting-teaching" typeface (single-storey a and g, like Vietnamese primary-school handwriting) so IPA and pinyin tone marks are read without confusion.

### Two clearly different directions

**Direction A: "Vở ô li" (proposed).** Slightly bluish white paper, graphite text, actions in purple ink, and one vertical red margin line running through every screen, dividing the page into margin (time, milestones, comments) and body (content).
No cards: everything sits directly on the paper; only flashcards are raised objects. One "handwriting-teaching" family (Andika) for Latin script, Kai (楷体, regular script) for Chinese characters.
The single moment of motion: the margin line is ruled from top to bottom when a study session starts, then purple ink gradually seeps down the line as time passes.

**Direction B: "Bảng xanh lớp tối" (dark green classroom chalkboard).** Dark by default: the moss green of a classroom chalkboard (#1F3A33), chalk-white text, one yellow chalk accent.
Centred layout like writing on a board, one "board" of content per screen. Motion is the gesture of wiping the board when a card is done.
Dark is the primary theme; light mode is a secondary "whiteboard".

**A was chosen because:** (1) long notes and many-stroke Chinese characters read far better on a light background, while B forces long reading on dark; (2) a phone outdoors while commuting needs a light background;
(3) B easily turns into decoration (chalk, board eraser) and chalk fonts are very kitsch; A has a real structure (margin = time) to build on; (4) A still has its own dark mode (carbon paper), whereas B's light mode is only secondary.

---

## Step 2. Token system for direction A

### Colour
Five named colours. Secondary shades (muted text, strong borders, highlight backgrounds) are variants of a named colour, not new colours.

| Name | Role | Light | Dark ("carbon paper") |
|---|---|---|---|
| **Giấy vở** (notebook paper) | Page background | `#F6F7FB` | `#1C1A30` |
| └ Giấy thẻ (card stock) | Flashcard face, inputs, dialogs | `#FFFFFF` | `#25233F` |
| **Than chì** (graphite) | Content text | `#25233A` | `#E8E6F4` |
| └ Than chì mờ (faded graphite) | Secondary text, margin | `#5C5A72` | `#ABA8C6` |
| **Mực tím** (purple ink) | Learner's writing, primary button, links, focus ring, progress | `#4B2E9E` | `#B4A3F2` |
| └ Nước tím (purple wash) | Selected/highlighted background, current lesson row | `#ECE8F8` | `#2E2950` |
| **Lề đỏ** (red margin) | Margin line, 田字格 grid. **Strokes only, never small text** | `#D3445A` | `#E27A8B` |
| └ Bút đỏ (red pen) | "Wrong" marks, errors, delete button | `#AD1F33` | `#F1949F` |
| **Dòng kẻ** (ruled line) | Light dividers (decorative, never required to carry meaning) | `#CFD3EA` | `#3A375C` |
| └ Dòng kẻ đậm (dark ruled line) | Input borders, secondary button borders (needs 3:1) | `#7F84AD` | `#77739F` |

Dark mode is not an inversion: the background is the blue-violet of carbon paper (~8% lightness, not near-black), purple ink becomes a pale, low-saturation lavender (not neon),
the red margin becomes a soft coral pink, and cards have no shadow but sit one step lighter than the background. Follows the system setting by default, with a "Sáng / Tối" (Light / Dark) toggle in settings.

**Contrast (WCAG 2.x, computed with the `contrast.py` script, relative luminance formula):**

| Pair | Light | Dark | Used for | Passes |
|---|---|---|---|---|
| Than chì / Giấy vở | 14.21 | 13.76 | Content text | AAA |
| Than chì / Giấy thẻ | 15.22 | 12.26 | Text on cards | AAA |
| Than chì mờ / Giấy vở | 6.21 | 7.38 | Secondary text, margin | AA |
| Than chì mờ / Giấy thẻ | 6.64 | 6.58 | Secondary text on cards | AA |
| Mực tím / Giấy vở | 8.98 | 7.63 | Links, learner's text, focus ring | AAA |
| Mực tím / Nước tím | 8.00 | 6.11 | Current lesson row | AA |
| Than chì / Nước tím | 12.65 | 11.01 | Text in selected area | AAA |
| Primary button text (Giấy thẻ on Mực tím / Giấy vở on Mực tím) | 9.62 | 7.63 | Primary button | AAA |
| Bút đỏ / Giấy vở | 6.49 | 7.64 | Errors, "wrong" marks | AA |
| Bút đỏ / Giấy thẻ | 6.95 | 6.81 | "Wrong" marks on cards | AA |
| Lề đỏ / Giấy vở | 4.13 | 5.96 | Margin line, 田字格 grid (UI, needs 3:1) | AA UI; **never for small text** in light |
| Dòng kẻ đậm / Giấy vở | 3.38 | 3.82 | Input borders, secondary buttons | AA UI |
| Dòng kẻ đậm / Giấy thẻ | 3.62 | 3.41 | Input borders on cards | AA UI |
| Dòng kẻ / Giấy vở | 1.39 | 1.52 | Decoration only, carries no information | (not required) |

There is no "success" green. Right/wrong is marked the way a teacher marks: wrong is red pen + the word "Sai" (Wrong), right is purple ink + the word "Đúng" (Right). Never colour alone.

### Type

**Two voices, split by writing system, not by "heading/body":**

| Role | Font | Reason |
|---|---|---|
| All Latin script (Vietnamese, English, French, IPA, pinyin), UI and long reading | **Andika** (SIL, OFL), 400 and 700, with italics | Designed for beginning readers: single-storey a and g, clearly distinct I l 1, close to Vietnamese primary-school handwriting. Full IPA and tone marks. |
| Simplified Chinese | **LXGW WenKai Screen** (霞鹜文楷, OFL; npm package `lxgw-wenkai-screen-webfont`) | Kai (楷体) is the textbook style used to teach writing; strokes resemble handwriting, unlike Hei/Song. The "Screen" version is heavier for screens. |
| Code (SQL, PySpark) in notes and Databricks questions | System stack: `ui-monospace, "Cascadia Code", Consolas, "SF Mono", monospace` | Only for real code blocks. No monospace for labels or figures. |

**Glyph coverage verified (not guessed):** downloaded the original TTFs from `github.com/google/fonts` and the subset files from the Fontsource CDN, and read the `cmap` tables with fontTools.
- Andika-Regular.ttf: full Vietnamese (all of ă â đ ê ô ơ ư × 5 tone marks, upper and lower case), French (œ æ ç « »), IPA (ə æ ʃ ʒ ˈ ˌ ː ɪ ʊ ɔ ɑ ɜ ʌ θ ð ŋ ɛ ʁ ɥ ø ɲ, nasal tilde U+0303), pinyin (ā á ǎ à … ǖ ǘ ǚ ǜ).
- Fontsource API `andika`: subsets latin, latin-ext, vietnamese, cyrillic(-ext); weights 400/700; normal + italic; OFL-1.1.
  **But** the combined Fontsource subset files are missing **θ (U+03B8)** because Andika on Fontsource has no greek subset.
- (Tried Gentium Book Plus as a reading font: the original TTF has full coverage, but the Fontsource subsets lack 17 IPA characters. Rejected, see Step 3.)
- LXGW WenKai Screen 1.7.0: the CSS is split into 97 `unicode-range` chunks; sample HSK characters (学 们 话 汉 语 我 你 他 好 谢 再 见 吃 喝 飞 机) all fall within the declared ranges.
  Fontsource `lxgw-wenkai` has only a latin subset and an empty `unicodeRange`, so Fontsource is **not** used for this font.

**Self-hosting plan:**
1. Andika: take the original TTF from google/fonts and subset it with `pyftsubset` into woff2 in 3 ranges: Latin + Latin-ext + Vietnamese; IPA + combining marks (U+0250–02FF, U+0300–036F); minimal Greek (θ). Each chunk gets its own `@font-face` with a `unicode-range`.
2. LXGW WenKai Screen: import `lxgw-wenkai-screen-webfont/lxgwwenkaiscreen.css` (the browser only downloads chunks containing visible characters). Placed **after** Andika in the stack so Latin/pinyin is always Andika.
3. Stacks:
   - `--font-text: "Andika", "LXGW WenKai Screen", "Segoe UI", "Noto Sans", sans-serif;`
   - `--font-han: "LXGW WenKai Screen", "KaiTi", "STKaiti", "Kaiti SC", "Noto Sans SC", "Microsoft YaHei", "PingFang SC", sans-serif;`
   - Elements containing Chinese characters get `lang="zh-Hans"`, IPA gets `lang="en-fonipa"` / `fr-fonipa`, pinyin `lang="zh-Latn-pinyin"`.
4. `font-display: swap` for Andika; `optional` won't do for WenKai (Chinese characters are the main content of the card), so use `swap` and keep the system Kai fallback.

**Size scale** (base 16px = 1rem; steps follow Bringhurst's classical scale, not a geometric ratio):

| Token | px / rem | Weight | Line-height | Used for |
|---|---|---|---|---|
| `--t-small` | 13 / 0.8125 | 400 | 1.45 | Margin notes, keyboard shortcuts |
| `--t-ui` | 15 / 0.9375 | 400, 700 | 1.45 | Buttons, navigation, field labels |
| `--t-body` | 17 / 1.0625 | 400 | 1.65 | Reading: notes, explanations, questions |
| `--t-lead` | 21 / 1.3125 | 400 | 1.45 | Screen opening line ("Tối nay, khoảng 45 phút", Tonight, about 45 minutes) |
| `--t-h` | 24 / 1.5 | 700 | 1.35 | Screen titles, lesson names |
| `--t-word` | 36 / 2.25 | 400 | 1.3 | Word on the card face (Latin) |
| `--t-han` | 72 / 4.5 | 400 | 1 | Chinese character in the 112px 田字格 square |

- Letter-spacing: 0 at every size. No tracking, no ALL CAPS. 36px and above: −0.01em.
- Minimum line-height 1.3, headings included, because Vietnamese stacks diacritics (Ễ, Ở, Ậ) and IPA has marks above and below (ɛ̃).
- Line length: reading body `max-width: 34em` (~66 characters). Exam questions 36em.
- Bold only for headings and the answer the learner chose. Italic for example sentences (the language being learned); italic is not used for emphasis in Vietnamese.
- Hours and card counts use Andika's default figures; `font-variant-numeric: tabular-nums` only in the timer and result tables.

### Space and shape
- **ô li unit = 4px, large square = 16px** (ô li notebook: 1 large square divided into 4 small lines). Spacing scale: `4, 8, 12, 16, 24, 32, 48, 64, 96`.
  Vertical space between items on a page is a multiple of 16; within an item, a multiple of 4.
- **Radius by level, not one shared value:**
  - Pages, sections, lists, table of contents, notes: **0**, because they are not boxes; they are writing on paper (there is no frame to round).
  - Buttons, inputs, track tags: **3px** (pen tip, nearly square).
  - Flashcards, dialogs: **10px** (corner of a pre-cut card).
  - 田字格 square: 0 (printed grid).
- **Borders:** only where there is a real boundary: inputs (Dòng kẻ đậm), result tables (Dòng kẻ), the margin line (Lề đỏ, 2px). No borders around content sections.
- **Shadows:** only flashcards and dialogs, because they are objects lying *on top of* the paper:
  `0 1px 0 rgba(37,35,58,.08), 0 8px 20px -10px rgba(37,35,58,.35)` (shadow tinted graphite, offset downward, not a flat grey shadow).
  Dark: no shadow; Giấy thẻ lighter than the background + 1px Dòng kẻ border.
- **Focus:** 2px Mực tím outline, 2px offset, on every interactive element. Touch targets ≥ 44×44px on mobile.

### Layout
**In one sentence:** every screen is a notebook page: a narrow margin column left of the red line holds the "when" (date, duration, deadline, score), the body column on the right holds the "what", left-aligned, max 34em wide.

- Desktop: 168px margin, 2px red line, 32px gap, 34–40em body. The whole page sits off to the left (starting 64px from the edge), not centred on screen: a notebook open on a desk, not a poster.
- Navigation: one line of text at the top, in the body column: `Hôm nay  Lộ trình  Ghi chú  Ôn tập  Nhìn lại` (Today, Path, Notes, Review, Look back). The current page is underlined 2px in Mực tím. No icons, no sidebar.
- Mobile (≤ 640px): the red line stays at x = 16px; margin content becomes the first line of each item (Than chì mờ, small size). Navigation moves to the bottom: 5 text labels, each ≥ 44px tall.
- **Left-aligned** wherever there is reading or list scanning (Vietnamese readers scan from the left margin).
  **Centred** in only two places: the flashcard face (the card is an object, text sits in the middle of the card) and the Chinese character in the 田字格 square (practice squares are always centred).

**Today, desktop (~1280px):**
```
      Hôm nay   Lộ trình   Ghi chú   Ôn tập   Nhìn lại                     Sáng/Tối
      ‾‾‾‾‾‾‾
 Thứ Bảy 28/11       ┃  Tối nay, khoảng 45 phút
                     ┃
 12 phút             ┃  1  Ôn 42 thẻ đến hạn
                     ┃     18 tiếng Trung, 15 IELTS, 9 Databricks
                     ┃     [ Ôn 42 thẻ ]     Chỉ ôn tiếng Trung
                     ┃
 25 phút             ┃  2  Học tiếp: Spark shuffle và partition
                     ┃     Data engineering, chương 3, bài 2
                     ┃     [ Bắt đầu 25 phút ]
                     ┃
 8 phút              ┃  3  Test ngắn Databricks: Delta Lake, 10 câu
                     ┃     Lần trước đúng 6/10
                     ┃
                     ┃  Còn dở
 2 ngày trước        ┃  SCD type 2 khác snapshot ở chỗ mỗi lần đổi giá trị…
                     ┃
 Hạn thi             ┃  Tuần này bạn học 3 buổi, tổng 2 giờ 10 phút.
 Databricks 09/01    ┃  Nhìn lại tuần vào Chủ nhật.
 còn 42 ngày         ┃
```
UI copy is Vietnamese. Key labels: Thứ Bảy = Saturday; "Tối nay, khoảng 45 phút" = Tonight, about 45 minutes; "Ôn 42 thẻ đến hạn" = Review 42 due cards; "Chỉ ôn tiếng Trung" = Review Chinese only; "Học tiếp" = Continue; "Bắt đầu 25 phút" = Start 25 minutes; "Test ngắn … 10 câu" = Short test … 10 questions; "Lần trước đúng 6/10" = Last time 6/10 correct; "Còn dở" = Unfinished; "Hạn thi … còn 42 ngày" = Exam date … 42 days left; last lines = "This week you studied 3 sessions, 2 h 10 min in total. Weekly look-back on Sunday."

Numbered 1–2–3 because this is a real suggested order (review before new material, test last). Only one primary button (solid purple ink): the first step not yet done. Later steps are outlined buttons.

**Today, mobile 360px (commuting: review is the main job):**
```
┃ Thứ Bảy 28/11
┃ Tối nay, khoảng 45 phút
┃
┃ 12 phút
┃ 1  Ôn 42 thẻ đến hạn
┃    18 tiếng Trung, 15 IELTS,
┃    9 Databricks
┃ ┌──────────────────────────┐
┃ │ Ôn 42 thẻ                │  (cao 48px, rộng hết cột)
┃ └──────────────────────────┘
┃   Chỉ ôn tiếng Trung (18)
┃
┃ 25 phút
┃ 2  Học tiếp: Spark shuffle…
┃    [ Bắt đầu 25 phút ]
┃
┃ Hạn thi Databricks 09/01,
┃ còn 42 ngày
──────────────────────────────
 Hôm nay Lộ trình Ghi chú Ôn tập Nhìn lại
```
UI copy is Vietnamese (labels as in the desktop wireframe above); the annotation "(cao 48px, rộng hết cột)" means 48px tall, full column width.

**Focus session, desktop:** navigation disappears; only the margin, the lesson and the quick-note box remain.
```
                                                         Kết thúc sớm
 Bắt đầu 19:42       ┃  Spark shuffle và partition
                     ┃  Data engineering, chương 3, bài 2
                     █
 còn 17 phút         █  Đọc: Spark docs, mục "Shuffle operations"  (mở tab mới)
                     █  Câu hỏi cho bài: wide transformation nào
 (mực tím thấm từ    ┃  gây shuffle, và vì sao groupByKey tốn hơn
  trên xuống: đã     ┃  reduceByKey?
  học 8/25 phút)     ┃
                     ┃  Ghi nhanh
                     ┃  ┌────────────────────────────────────────┐
                     ┃  │ reduceByKey gộp trước ở từng partition │  (chữ mực tím)
                     ┃  │ nên dữ liệu qua mạng ít hơn            │
                     ┃  └────────────────────────────────────────┘
                     ┃  Tự lưu. Đã lưu ghi chú lúc 19:51
```
UI copy is Vietnamese. Key labels: "Kết thúc sớm" = End early; "Bắt đầu 19:42" = Started 19:42; "còn 17 phút" = 17 min left; margin annotation = purple ink seeps down from the top: 8/25 minutes studied; "Đọc: … mục" = Read: … section (opens in a new tab); "Câu hỏi cho bài" = Guiding question: which wide transformations cause a shuffle, and why is groupByKey more expensive than reduceByKey?; "Ghi nhanh" = Quick note (the note text, in purple ink: reduceByKey combines within each partition first, so less data crosses the network); "Tự lưu. Đã lưu ghi chú lúc 19:51" = Autosaves. Note saved at 19:51.

- The margin line is the clock: a 4px segment of purple ink runs down the red line, its length matching the time elapsed. "còn 17 phút" (17 min left) counts in minutes only (no seconds, less anxiety).
- Time's up: no jarring sound, no confetti. The line fills with purple ink, and the page body changes to: "Hết 25 phút. Ghi lại một câu: hôm nay bạn hiểu thêm điều gì?" (25 minutes done. Write one sentence: what did you understand better today?) + `[ Lưu và đánh dấu đã học ]` (Save and mark as studied) `[ Học thêm 10 phút ]` (Study 10 more minutes).

### Other screens: different forms for different kinds of block
- **Path = textbook table of contents.** Chapters are really numbered (Chương 3, Chapter 3); each lesson is a line of text with a dot leader to its status written in words: "đã nắm" (mastered), "đang học" (learning), "chưa học" (not started).
  "đã nắm" lessons have a purple ink ✓ in the margin (a text character, not an icon set). The current position is a **bookmark**: a Nước tím row background and a 4px purple ink ribbon sticking out into the margin.
  The margin shows the date completed. No % bars, no rings.
- **Notes = a fair-copy notebook page.** No frame. 24px title, 17px/1.65 body, 34em. The margin shows the linked lesson ("Chương 3, bài 2", Chapter 3, lesson 2) and the date edited.
  Code blocks have a Nước tím background, mono. The editor is the same page (edit in place), no formatting toolbar: markdown typed by hand.
- **Review = card stock raised off the paper.** The only card with a shadow and 10px radius, centred, max 520px wide. Front: 36px word (or a 72px Chinese character in a 112px 田字格 square, red margin strokes, dashed cross in Dòng kẻ).
  Flipping: the back **opens out below** on the same card (the front stays, separated by a ruled line), the card grows taller over 200ms; no 3D rotation.
  Back: Vietnamese meaning, IPA/pinyin, Sino-Vietnamese reading, italic example sentence, a "Đọc to" (Read aloud) button.
  Four self-rating levels (named from the learner's point of view, the line below shows the next review interval, keys 1–4):

  | Key | Button | Sub-line (example) |
  |---|---|---|
  | 1 | **Quên mất** (Forgot) | gặp lại sau 1 phút (again in 1 minute) |
  | 2 | **Nhớ lờ mờ** (Vaguely remembered) | gặp lại sau 8 phút (again in 8 minutes) |
  | 3 | **Nhớ ra** (Recalled) | gặp lại sau 3 ngày (again in 3 days) |
  | 4 | **Thuộc rồi** (Know it by heart) | gặp lại sau 9 ngày (again in 9 days) |

  All four buttons share the outlined style, no traffic-light colours; "Quên mất" has red pen text. Margin to the left of the card: "còn 31 thẻ" (31 cards left).
- **Weekly look-back = timetable + reflection page.** Top: a weekday × track grid, cells show minutes as text ("35"), empty cells stay empty (no heatmap-style shading).
  Below: three reflection questions the learner answers in purple ink: "Tuần này điều gì vào đầu nhanh nhất?" (What sank in fastest this week?), "Chỗ nào còn vướng?" (Where are you still stuck?), "Tuần sau bỏ bớt hoặc thêm gì?" (What to drop or add next week?).
  Margin: the week (23/11–29/11), cards reviewed, lessons finished. No green/red arrows comparing with last week.
- **Short test:** one question per page, left-aligned, the real question number in the margin ("Câu 4/10", Question 4/10). Choosing an answer is a purple ink mark. Feedback appears right below the question: "Sai. Đáp án: …" (Wrong. Answer: …) in red pen in the margin + an explanation.
- **Long exam:** the left margin is a list of the 45 question numbers (a real sequence); answered questions get a purple ink dot, questions flagged for review get a red pen "?". The timer sits at the top of the margin, and the margin line is also time, as in a study session.
  After submitting it becomes a **marked paper**: the score "34/45" written in red pen at the top of the margin like a teacher's grade, "Đạt (cần 70%)" (Pass (70% needed)) or "Chưa đạt" (Not yet passed); a plain domain table (name, correct/total, %), no pie chart.
  Wrong answers have a red pen stroke in the margin and a "Giải thích vì sao sai" (Explain why it's wrong) button.
- **States:** *loading* = the margin line appears first, the body shows the line "Đang lấy thẻ đến hạn…" (Fetching due cards…) (no flashing skeleton); *empty* = an invitation to act (see copy);
  *error* = a red pen passage in the margin + an explanation in the body, with a fix button.

### Motion: one staged moment
**Ruling the margin when a session starts.** Pressing "Bắt đầu 25 phút": navigation and other items fade (150ms), the red line is ruled from the top of the page to the bottom as if with a ruler (700ms, ease-out),
then the lesson body appears. From then on purple ink seeps down the line in real time. This is the only scene in the whole app.
- Action feedback (allowed, because it shows what just changed): the card grows when flipped (200ms); when a lesson row becomes "đã nắm" the ✓ appears in the margin (120ms); "Lưu ghi chú" (Save note) changes to "Đã lưu ghi chú" (Note saved).
- No section fade-ins, no hover-lift on cards. `prefers-reduced-motion`: the line appears instantly, the card opens without motion.

### Product-specific principles
1. **The margin holds "when", the body holds "what".** Time, deadlines, scores, dates always live in the margin. Never lift a number into the body as a headline.
2. **Purple ink is the learner's hand.** Only what the learner does or writes (primary button, chosen answer, quick notes, reflections) is purple. Pre-existing content is graphite. One solid purple button per screen.
3. **Red is for marking.** The red margin is a ruled stroke; the red pen marks wrong answers and errors. Red is never used for decoration or nagging.
4. **Only flashcards are objects.** Everything else is writing on paper: no boxes, no shadows.
5. **Progress is written as sentences.** "Tuần này bạn học 3 buổi, tổng 2 giờ 10 phút" (This week you studied 3 sessions, 2 h 10 min in total), no percentage rings, no streaks.

### UI copy (examples)
| Where | Copy |
|---|---|
| Review button | `Ôn 42 thẻ` (Review 42 cards) → in session: `Lật thẻ` (Flip card) (Space) → finished: `Ôn xong 42 thẻ` (Reviewed 42 cards) |
| Session buttons | `Bắt đầu 25 phút` (Start 25 minutes), `Học thêm 10 phút` (Study 10 more minutes), `Kết thúc sớm` (End early) |
| Notes | `Lưu ghi chú` (Save note) → `Đã lưu ghi chú` (Note saved) |
| Test/exam | `Làm test 10 câu` (Take a 10-question test), `Nộp bài` (Submit), `Đánh dấu xem lại` (Flag for review), `Giải thích vì sao sai` (Explain why it's wrong), `Thêm câu này vào thẻ ôn` (Add this question to review cards) → `Đã thêm vào thẻ ôn` (Added to review cards) |
| Card | `Đọc to` (Read aloud), `Hỏi AI về từ này` (Ask AI about this word) |
| Empty: no due cards | "Hôm nay không còn thẻ đến hạn. Học tiếp bài Spark shuffle, 25 phút?" (No more due cards today. Continue the Spark shuffle lesson, 25 minutes?) + `Bắt đầu 25 phút` |
| Empty: no notes yet | "Chưa có ghi chú nào. Viết lại một điều bạn vừa hiểu, ví dụ CDC khác batch ở đâu, dù chỉ một câu." (No notes yet. Write down one thing you just understood, e.g. how CDC differs from batch, even just one sentence.) + `Viết ghi chú` (Write a note) |
| Empty: week not reviewed | "Tuần này chưa nhìn lại. Ba câu hỏi, khoảng 5 phút." (This week hasn't been looked back on. Three questions, about 5 minutes.) + `Nhìn lại tuần này` (Look back on this week) |
| Save error | "Chưa lưu được ghi chú vì mất kết nối. Nội dung vẫn còn trên máy này; bấm Lưu ghi chú khi có mạng." (Couldn't save the note because the connection was lost. The content is still on this device; press Save note when you're back online.) |
| AI error | "Chưa tạo được giải thích: cả bốn nhà cung cấp AI đều báo lỗi lúc 21:04. Thử lại sau vài phút, hoặc đọc giải thích có sẵn bên dưới." (Couldn't generate an explanation: all four AI providers returned errors at 21:04. Try again in a few minutes, or read the existing explanation below.) |
| Login error | "Mã truy cập không đúng. Kiểm tra APP_TOKEN trong cài đặt Worker rồi nhập lại." (Wrong access code. Check APP_TOKEN in the Worker settings and enter it again.) |
| Exam time up | "Hết 90 phút, bài đã tự nộp. Bạn làm 41/45 câu." (90 minutes are up, the exam was submitted automatically. You answered 41/45 questions.) |

Rules: no generic "Tiếp tục" (Continue), "OK", "Xem thêm" (See more); no "Rất tiếc" (We're sorry); no exclamation marks; no "→" at the end of buttons.

---

## Step 3. Self-critique

### "Given a similar brief for another learning app, would I produce exactly this?"

| Initial decision | A default? | What changed, and why |
|---|---|---|
| Core idea "notebook" | **Yes.** The notebook is the theme of countless note-taking apps. | Narrowed to the *Vietnamese ô li notebook*: purple ink, red margin, carbon paper. Dropped the ô li grid pattern covering the background entirely (the accessory that got cut). Kept only the margin line, and gave it a real job: time axis and clock. |
| Warm ivory paper background | **Yes**, and hits ban #1. | Changed to bluish white `#F6F7FB` (the colour of Hồng Hà/Campus notebook paper under fluorescent light), no yellow cast. |
| Purple accent | **At risk:** purple/indigo (#6366F1, #7C3AED) is the familiar "AI SaaS" colour. | Ink purple `#4B2E9E`, dark and redder than indigo; no gradients, no large purple areas; used only as ink (text, strokes, one solid button per screen). The source is fountain-pen ink, not a brand. |
| Be Vietnam Pro font | **Yes.** The reflex choice for every Vietnamese product. | Andika: a reading-teaching typeface, single-storey a/g like primary-school handwriting, full IPA. Tied to the "going back to school" idea. |
| Add a long-reading serif (Gentium Book Plus) for notes | **Yes:** "sans for UI, serif for reading" is a formula. Also, the Fontsource subsets lack 17 IPA characters. | Dropped. A single Latin family; the real distinction is Latin (Andika) vs. Chinese (Kai). |
| Chinese in Noto Sans SC | **Yes.** | LXGW WenKai Screen, the Kai style used to teach writing, paired with the 田字格 grid. Noto Sans SC is only a fallback. |
| 3D-flip flashcard, centred, with shadow | **Yes:** every flashcard app does this. | Kept centring and shadow (the card is a real object). Dropped 3D rotation: the back opens *below* the front, so question and answer are both visible. Chinese characters in the 田字格 grid. Four buttons named from the learner's point of view. |
| Today opens with a big "42 cards" + secondary metrics | **Yes**, hits ban #8. | The sentence "Tối nay, khoảng 45 phút" (Tonight, about 45 minutes) + an ordered 3-step plan. Numbers live inside sentences or in the margin. |
| Streak + 20-week heatmap on Today | **Yes**, hits ban #10 and resembles GitHub/the dashboards at work. | Both dropped (see below). |
| Left sidebar with icons | **Yes.** | One line of text navigation; the left margin is reserved for time. Mobile: 5 text labels at the bottom. |
| Exam results as pie/bar charts coloured by domain | **Yes.** | A marked paper: red pen score in the margin, domain table in text, wrong answers struck in red. |
| Weekly look-back as a bar chart | **Yes.** | A timetable with minutes written in + three reflection questions. |
| Green for "right/mastered" | **Yes.** | No green. Right/mastered is purple ink + words; wrong is red pen + words. |
| Dark mode = #121212 background + white text | **Yes**, close to ban #2. | "Carbon paper" `#1C1A30`, low-saturation lavender, no neon. |
| Fade-in on page load | **Yes.** | Only one scene: ruling the margin when a session starts. |

### Streak and heatmap: decision
- **Streak: dropped.** It is exactly ban #10, and it punishes a working person who has a busy evening (one night off "breaks the streak"), contrary to the "my own study desk" feeling.
- **20-week heatmap: removed from Today.** It is GitHub-contribution-style coloured squares, exactly the kind of dashboard the user stares at all day, and it answers "have I been diligent?" instead of "what do I study tonight?".
- **Replaced with:**
  1. Today: one sentence at the bottom of the page, "Tuần này bạn học 3 buổi, tổng 2 giờ 10 phút." (This week you studied 3 sessions, 2 h 10 min in total.), and the nearest exam date in the margin.
  2. Weekly look-back: a weekday × track timetable with minutes written as text, plus reflection. Browse earlier weeks with "Tuần trước" (Previous week) / "Tuần sau" (Next week).
- `study_days` stays in the backend (needed for weekly totals); the streak field is removed from the Today API.

### Checked against the ban list
| # | Banned item | How it's avoided |
|---|---|---|
| 1 | Cream background + high-contrast serif + terracotta | Bluish white `#F6F7FB` background, low-contrast Andika sans, ink purple and margin red accents. No serif. |
| 2 | Near-black background + one neon colour | Dark is blue-violet carbon paper `#1C1A30`; low-saturation lavender accent `#B4A3F2`; soft margin red `#E27A8B`. |
| 3 | Newspaper: hairlines, radius 0, dense text columns | Only one meaningful 2px vertical line; no horizontal rules between items; radius by level (0/3/10); 34em body column, 16–48px breathing room. |
| 4 | Identical SaaS cards | No cards other than flashcards. Lessons, notes, questions, goals each have their own form (table of contents, page, exam paper, margin line). Graphite-tinted shadow, cards only. No gradients. |
| 5 | Template chrome | No tracked ALL CAPS; no "A · B · C" strings (meta written as sentences or on separate lines; rename the "Lỗi sai · <track>" (Mistakes · <track>) deck, see backend); no "WORD — phrase" labels; graphite `#25233A` instead of #111; monospace only for code blocks; no "→" at the end of buttons. |
| 6 | Highlighting one word in a heading | Headings in one colour, one weight. |
| 7 | Decorative 01/02/03 numbers | Numbers only for real sequences: tonight's plan 1–2–3, chapters/lessons, question 4/10. No leading zeros. |
| 8 | Hero big number + label + gradient | Today opens with a 21px sentence; numbers live inside the sentence or in the margin. |
| 9 | Fade-slide-up on every section, hover on every card | One single scene (ruling the margin). Hover only changes link/button underlines, never lifts blocks. |
| 10 | Gamification: streaks, badges, confetti, % rings | Streak and heatmap dropped; no badges, no confetti at session end; progress written as sentences; the path says "đã nắm/đang học/chưa học" (mastered/learning/not started). |
| 11 | Icon sets sprinkled everywhere, emoji | No icon set. The only symbols are ✓ and ? as text characters in the margin, meaning grading marks. The "Đọc to" (Read aloud) button is text. No emoji. |

### Remaining concerns
- Andika only has 400/700: hierarchy must rely on size and margin position. Accepted, as a discipline.
- WenKai is heavy (~30 MB in total), but split into 97 chunks; HSK 1–2 pulls only a few. Need to measure first load on 4G when coding.
- Mobile loses the real margin column; the red line remains but time moves into the first line. Needs testing on a real device to see whether it still "is a notebook".

---

## Questions for the product owner
1. **Where does lesson content live?** (a) authored in the app (markdown, read right inside the session) or (b) only links to external material (books, Databricks Academy, videos) plus guiding questions.
   The session wireframe assumes (b) + a short guidance paragraph; (a) needs a long-reading screen inside the session.
2. **Session: one continuous block or split into intervals?** The proposed default is one 25-minute block, with "Học thêm 10 phút" (Study 10 more minutes). For repeating 25/5 Pomodoro-style intervals, the margin line would be segmented.
3. **Is the "Tonight" plan arranged by the app or by you?** Proposal: the app arranges it with simple rules (due cards → next lesson of the track with the nearest exam → short test), and you can reorder or skip steps.

## Required backend changes
| Need | Proposed data / API |
|---|---|
| Chapter–lesson path | Tables `chapters` (track_id, order, name), `lessons` (chapter_id, order, name, `est_minutes`, `guide_md` or `resource_url`, related deck/domain). YAML `content/tracks/<id>/path.yaml`. |
| Lesson status | `lesson_progress` (lesson_id, status: `todo`/`learning`/`mastered`, `started_at`, `mastered_at`). |
| Focus sessions | `focus_sessions` (id, nullable lesson_id, `planned_min`, `started_at`, `ended_at`, `ended_early`, `extra_min`). Minutes count toward `study_days`. |
| Notes | `notes` (id, track_id, nullable lesson_id, title, `body_md`, `kind`: `quick`/`long`, nullable `session_id`, created_at, updated_at). Quick notes in a session autosave (debounced) and can be turned into long notes. AI card generation from notes already has an endpoint. |
| Weekly look-back | `weekly_reflections` (week_start in Vietnam time, Monday, `answers` JSON for the three questions, updated_at). The API also returns the weekday × track grid (minutes, cards, lessons finished) from `study_days` + `focus_sessions` + `review_log`. |
| Goals / exam dates | `goals` (track_id, name, `target_date`, e.g. "Databricks DE Associate 09/01/2027", "DELF A2 06/2027"). |
| Today API | `GET /api/today` returns: due cards per track + estimated minutes (from average time in `review_log`), next lesson, suggested short test (weakest domain), unfinished notes, nearest exam date, weekly totals (sessions, minutes). **Remove streak and the 20-week heatmap from the response.** |
| More for cards | Return the next review intervals for all 4 levels with the card (already planned); add a separate `han_viet` field for Chinese cards (currently probably stuffed into `back`). |
| Review duration | `review_log` stores `duration_ms` per rating to estimate "khoảng 12 phút" (about 12 minutes). |
| Settings | `settings`: `session_minutes` (default 25), `theme` (`system`/`light`/`dark`). |
| Naming | Rename the auto-generated deck "Lỗi sai · <track>" (Mistakes · <track>) to "Câu làm sai (<tên track>)" (Questions answered wrong (<track name>)) to avoid the middle-dot string (ban #5). |

---

## Step 4. Built (summary)
- Source: `src/` (React 19 + react-router), `vite.config.ts`, `index.html`. Tokens in `src/styles/tokens.css`, page frame in `base.css`, per-screen forms in `screens.css`. No hard-coded colours outside `tokens.css`.
- Fonts: `scripts/build-fonts.py` downloads the original Andika TTFs from google/fonts and subsets them into `public/fonts/andika-{regular,bold,italic}.woff2` (~110 KB each; verified full Vietnamese, French, IPA including θ, pinyin).
  Chinese: `lxgw-wenkai-screen-webfont`, using the **GB** version (`lxgwwenkaigbscreen.css`, strokes following the mainland simplified-character standard), 97 `unicode-range` chunks.
- Layout: `Page` (margin line + navigation) and `Row` (margin cell + body cell) used on every screen. On mobile, margin content becomes the first line of the item, red line at x = 16px.
- Staged moment: pressing "Bắt đầu 25 phút" rules the margin line from top to bottom (700ms), then the lesson body appears; purple ink gradually seeps down the line over time. The long exam reuses this line as its clock, but without the ruling scene.
- Differences from Step 2:
  - The four self-rating buttons became the bottom edge of the card (see Step 5).
  - Multiple-choice answers are ruled lines; choosing one circles the letter.
  - Tonight's plan has "Để sau cùng" (Do last) and "Bỏ qua tối nay" (Skip tonight), stored per day in localStorage.

## Step 5. Post-build self-critique
Screenshots taken with Playwright (Chrome) at 1280px and 360px, light and dark, for every screen. Below are three places that still looked "like a template" and how they were fixed:

| Still template-like | Why | Fixed |
|---|---|---|
| Multiple-choice answers as 4 rounded bordered boxes with radio buttons | The default quiz UI of every app | Each answer is a line on the question sheet. Choosing one **circles** the letter A/B/C/D in purple ink, just like circling answers on a paper exam. The radio input remains (hidden) for keyboard and screen reader use. |
| The four self-rating buttons as 4 identical bordered boxes below the card | A miniature "SaaS card" set (ban #4) | The four levels became **the bottom edge of the card itself**: a ruled strip split into 4 cells (2×2 on mobile), no separate borders, no separate radius. Rating is something done on the card, not on a separate panel of buttons. |
| Repeated labels and copy that misstated what would happen | Template chrome (ban #5) and copy-rule violations | Short tests dropped the repeated track name in the margin (the title already has it). The review button becomes "Học 20 thẻ mới" (Learn 20 new cards) when no cards are due (previously "Ôn 20 thẻ", Review 20 cards). Concept cards show "Hỏi AI về thẻ này" (Ask AI about this card), no longer "về từ này" (about this word). Review intervals under 1 minute read "1 phút" (1 minute), not "dưới 1 phút" (under 1 minute). |

Other bugs fixed while reviewing the screenshots:
- "còn 25 phút" (25 min left) in the session margin had its colour overridden by the `.m strong` selector, losing the purple ink colour.
- The note editor remounted when a new note received its id (flicker mid-typing). Merged `/notes/new` into `/notes/:id`.

**The single memorable element:** the red margin line. It divides every page into "when" and "what", and in a study session it is the clock itself: purple ink seeping down as time passes.

**Remaining, not fixed:**
- The track filter on Review is still a default select box.
- Disabled buttons are only dimmed (opacity).
- Track names, deck names and test titles (server-generated) still contain " — ". Needs changing in content and backend, not in the UI.
