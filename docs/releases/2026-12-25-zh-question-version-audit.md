# Chinese question-only revision audit (2026-12-25)

This is a narrow revision of the Chinese question source in draft #6. The current 101 stem-derived identities and all four tone-sandhi concept associations are retained logically. Sixteen reviewed existing-stem payload corrections are introduced as deterministic new versions, with explicit retirement and mastery lineages; no existing payload is overwritten by this release. The version manifest records the exact source fingerprint and the old/new IDs.

## Accepted revisions

The row numbers below are one-based in each source file.

| Source | Rows | Scope |
| --- | --- | --- |
| characters-pinyin.yaml | 4 | Distinguish the first and neutral-tone second character of 妈妈. |
| characters-pinyin-2.yaml | 8 | Accept caron or number notation for the expressly tone-bearing spelling of 水, not a visually similar breve. |
| grammar.yaml | 1, 4, 6, 7, 9 | Clarify adjective predicates, measure words, negation, 是…的, and 的 without absolute rules outside the prompt. |
| grammar.yaml | 5, 10 | Remove ambiguous negative or emphatic distractors. |
| grammar-2.yaml | 2, 8, 11 | Remove alternatives that can be valid in context; keep the intended tested grammar. |
| grammar-2.yaml | 9 | Clarify the 把 complement rule for this exact example. |
| vocabulary.yaml | 7 | Remove a regional/register-dependent distractor. |
| vocabulary-2.yaml | 7, 9 | Select by the requested meaning and avoid duplicating 钱 in a two-character blank. |

Each is still the same learning item and is grouped with its historical ID for mastery; raw attempts and review records retain the concrete IDs. Seven corrections only change explanatory text and are also versioned.

## Deferred

- Five writing items revise substantive scoring instructions; review rubric policy separately before versioning them.
- The 女 pinyin prompt does not explicitly demand tone notation, so removing existing input variants would be ambiguous without a clarified question or confirmed grading policy.
- The four proposed stem-ID replacements and the HSK3 blueprint/stage mapping remain outside scope.
- No lesson, path, card, or library content is modified here, and this revision does not supersede draft #6.

## Rehearsal

Generate baseline SQL from the exact published-source baseline candidate, raw SQL from reviewed question source without the new Chinese version manifest entries, and final candidate SQL with the entries. Use only `node scripts/seed.mjs --emit-sql <file>`, which does not contact D1. Set `ZH_BASELINE_SQL`, `ZH_RAW_CANDIDATE_SQL`, and `ZH_CANDIDATE_SQL` and run:

```sh
node --test --test-name-pattern "Chinese versioned bank" tests/second-brain.test.mjs
```

The disposable audit checks 101 active items, all historical payloads, exact new rendered payloads, other tracks, legacy/scoped/unscoped exam views and grading, concept links, user progress, mastery grouping, mistake-card retirement and review history, no-write replay, and foreign keys. The source release does not seed D1. Production publication still requires verification of the actually published source baseline, quota, and rollback floor.
