# Content (content/)

Each track is a folder `content/tracks/<track-id>/`. `npm run seed:local` / `seed:remote` reads all of it and loads it into D1.
IDs are derived from the content, so reloading updates rows instead of duplicating them, and cards or questions added in the app are kept.
`npm run validate` checks every file without touching the database.

```
content/tracks/<track-id>/
  track.yaml
  path.yaml                 # learning path (chapters → lessons)
  decks/<deck-id>.yaml
  questions/<domain-id>.yaml
```

## Concepts (shared knowledge graph)

Cross-track topics live in `content/concepts/<namespace>/<slug>.yaml`. A concept is a
stable identifier for an idea that may appear in several tracks; it is not a replacement
for a track-specific article. Track content can reference concepts in Markdown front
matter with `concepts: [data/delta-lake, data/lakehouse]`. Use a contextual article when
the explanation, platform, exam objective or exercise is meaningfully different.

Concept IDs use `namespace/slug`, for example `data/delta-lake` or `ai/rag`. The
`prerequisites` and `related` fields form the first version of the graph. Run
`npm run content:report` to inspect overlaps and `npm run content:check` to validate the
registry.

The same optional `concepts` list is supported on deck YAML, question files or individual
questions, step lessons, and path lessons. Use a string for the common case or an object
when a different role is useful, for example `concepts: [{id: data/delta-lake, role: exam}]`.

The learner is Vietnamese, so meanings and explanations in the seed content are written in Vietnamese.
Field names, structure and comments below are what matter for contributors.

## track.yaml

```yaml
id: en                     # lowercase a-z0-9-
kind: language             # language | tech | cert
name: IELTS 7.0+
description: Academic vocabulary, grammar, Writing Task 2.
lang: en-US                # text-to-speech voice (en-US, fr-FR, zh-CN). Omit for tech/cert tracks.
exam:                      # blueprint for the timed mock exam
  title: Thi thử IELTS
  questions: 30            # number of questions
  minutes: 45
  pass_pct: 70
  domains:                 # each id must match a file in questions/
    - id: grammar
      name: Grammar
      weight: 40           # relative weight
    - id: vocabulary
      name: Vocabulary
      weight: 40
    - id: writing
      name: Writing
      weight: 20
```

## decks/<deck-id>.yaml

```yaml
id: en-academic-1
name: Academic vocabulary 1
description: AWL sublist 1
cards:
  - front: analyse
    back: phân tích            # meaning in Vietnamese
    reading: /ˈæn.əl.aɪz/      # IPA, pinyin… (optional)
    example: We analysed the data from three surveys.
    tags: [awl, verb]
```

Chinese cards add `han_viet` (the Sino-Vietnamese reading in upper case, e.g. `HỌC SINH`) instead of putting it in `back`.

## path.yaml (learning path)

Lessons **do not contain lecture material**: only a short guide, guiding questions and links to external resources.
Each lesson is one focus session (25 minutes by default).

```yaml
chapters:
  - id: spark                 # unique within the track
    title: Xử lý dữ liệu với Spark
    lessons:
      - id: spark-shuffle     # unique within the track
        title: Shuffle và partition
        minutes: 25
        guide: |
          Đọc mục "Shuffle operations", rồi trả lời vào ô ghi nhanh:
          - Wide transformation nào gây shuffle?
          - Vì sao reduceByKey rẻ hơn groupByKey?
        resources:            # https only; every URL in the repo was checked to return 200
          - title: Spark RDD Programming Guide, Shuffle operations
            url: https://spark.apache.org/docs/latest/rdd-programming-guide.html#shuffle-operations
        deck: de-sql-spark    # related deck (optional)
        domain: processing    # related exam domain (optional)
```

## questions/<domain-id>.yaml

```yaml
domain: grammar
questions:
  - type: single             # one correct option; answer = 0-based index
    difficulty: 1            # 1 easy · 2 medium · 3 hard
    stem: She ___ in Hanoi since 2019.
    options: [lives, has lived, is living, lived]
    answer: 1
    explanation: "since + mốc thời gian → hiện tại hoàn thành."
  - type: multi              # several correct options; answer = list of indices
    stem: ...
    options: [...]
    answer: [0, 2]
    explanation: ...
  - type: text               # fill-in; answer = accepted answers (case and punctuation insensitive)
    stem: "Past participle of 'write': ___"
    answer: [written]
    explanation: ...
  - type: essay              # writing task; answer = rubric the AI grades against (out of 10)
    stem: "Some people think... Discuss both views (250 words)."
    answer: "Task response, coherence, lexical resource, grammar range & accuracy."
    explanation: Gợi ý dàn ý...
```

## Writing rules
- Original content only, factually correct; if unsure about a fact, leave it out.
- Single-choice questions need exactly one defensible answer; vary the position of the correct option.
- Certification questions follow the public exam outline and must never reproduce real or leaked exam items.

## library/<slug>.md (reading library)

Reading material that lives inside the app: grammar guides, vocabulary notes, concept explainers, exam strategy.
One Markdown file per article, with front matter. The article id is `<track-id>/<slug>` where `<slug>` is the file name without `.md`.

```markdown
---
title: Passé composé với avoir và être      # required
summary: Khi nào dùng avoir, khi nào dùng être, và cách chia phân từ quá khứ.   # one sentence, shown in lists
category: Ngữ pháp                          # free text, groups articles in the list: Ngữ pháp | Từ vựng | Chiến lược | Khái niệm | Dự án ...
level: A2                                   # optional: A1, A2, B1, 5.5-6.5, beginner, intermediate ...
minutes: 8                                  # optional estimated reading time
order: 3                                    # optional sort key inside its category
tags: [passé composé, động từ]              # optional
---

# Passé composé

Body in Markdown (GitHub flavour): headings, lists, tables, code blocks, bold, blockquotes.
```

Guidelines:
- Write the explanation in Vietnamese; examples in the target language, each followed by a Vietnamese translation.
- 400 to 900 words. Start with when to use it, then the rule, then examples, then common mistakes. A table for conjugations or case endings is welcome.
- Original text only. Do not copy from textbooks or websites.
- Link to related articles in the same track with `[text](/library/<track-id>/<slug>)`.
- Facts must be correct. If unsure, leave it out.

## Quality bar for decks and questions
- Every card has a correct, concise `back` in Vietnamese and a natural `example` (target language + Vietnamese translation in parentheses).
- `front` is unique across the whole track (the validator rejects duplicates); check existing decks first.
- Group decks by topic or by grammar point, 25 to 60 cards each, and name them so the learner knows what is inside.
- Questions: 4 options with exactly one clearly best answer, or `multi`, or `text` for fill-in. Write a Vietnamese `explanation` that says why the answer is right and why the strongest distractor is wrong. Vary the position of the right answer.

## learn/<slug>.yaml (step-by-step lessons)

A lesson is a short sequence of steps. A diagram sits in the middle; each step says which nodes appear, which arrows animate and which nodes are highlighted, with 2–4 sentences of explanation beside it. File name = lesson id. Validate with `node scripts/seed.mjs`.

```yaml
id: load-balancing              # a-z0-9-, equals the file name
chapter: Scaling                # chapter title; lessons with the same title are grouped
order: 4                        # sort key inside the track (use the same ordering as the course)
title: Load balancing
level: beginner                 # beginner | intermediate | advanced
minutes: 10
summary: Một câu tiếng Việt nói bài này giải quyết vấn đề gì.
learn:                          # 3-5 "Bạn sẽ học" items (tick-list)
  - Vì sao một server không đủ
diagram:
  nodes:                        # x 0-100, y 0-60; keep 8-60 px apart, no overlaps
    - { id: client, label: Client, kind: user, x: 10, y: 30 }
    - { id: lb, label: Load balancer, kind: lb, x: 45, y: 30 }
  edges:
    - { id: e1, from: client, to: lb, label: request }
steps:                          # 5-12 steps
  - title: Một server chịu hết tải
    tag: problem                # problem | idea | how | tradeoff | recap (chip in the side panel)
    body: |                     # Vietnamese; technical terms stay English; 2-4 short sentences, Markdown allowed
      Lúc đầu một server đủ dùng…
    key: Một câu "ý chính" nổi bật (optional)
    show: [client, lb]          # node ids visible in this step; omit = same as the previous step
    flow: [e1]                  # edge ids animated in this step
    focus: [lb]                 # node ids highlighted
    note: Chú thích ngắn dưới sơ đồ (optional)
check:                          # optional end-of-lesson quiz, 2-4 questions
  - q: Câu hỏi?
    options: ["A", "B", "C", "D"]
    answer: 1
    why: Giải thích ngắn.
```

A step can also carry things to hear. They replace the diagram when a lesson has none:

```yaml
    examples:                   # sentences: text + vi, optional literal (word for word) and reading (IPA, pinyin)
      - { text: "Ich komme aus Hue.", vi: "Quê tôi ở Huế.", literal: "tôi đến từ Huế" }
    sounds:                     # letters or words in a grid to tap; `say` is what the voice reads if it differs
      - { text: "W", reading: "/veː/", vi: "vê – Wasser" }
```

### Beginner stage ("Bắt đầu từ số 0")

Chapter `Bắt đầu từ số 0` is for a learner who knows nothing yet. Its lessons use `order` from -50 so they come first. `node scripts/content-quality.mjs --check` enforces the countable rules:

- Order: first phrases, alphabet, sounds, then one sentence pattern at a time. Use only words and grammar already met, or translate them on the spot.
- One point per step, at least two realistic examples each, every example with its natural Vietnamese meaning.
- Teach chunks, not single words. Give the word-for-word meaning only where it differs from what a Vietnamese speaker would say.
- Cards live in `<track>-start` decks. `example` holds the first example, `extra.examples` the others, `extra.use` the situation and `extra.literal` the word-for-word meaning.

New cards come up in path order: a deck starts at the first path lesson whose `deck:` names it.

Node `kind` (colours the node): `user`, `client`, `server`, `service`, `lb`, `cache`, `db`, `queue`, `storage`, `cdn`, `cloud`, `generic`. Keep labels under about 18 characters. A lesson links to a library article with `[text](/library/<track>/<slug>)`.
Quality bar: every step must change something on the diagram (a new node, a new flow or a new focus); do not repeat the same picture for two steps; no filler; facts must be correct.
