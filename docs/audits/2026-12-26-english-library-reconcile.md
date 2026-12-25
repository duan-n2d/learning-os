# English library reconciliation

This is the article-only remainder of source PR #4 (reviewed head `d5de9faca1aa5b5aaca8873b29d96d3d8547f9c7`), reconciled against main `7cbfa892ab632aca2440675e3250a96d04ce2757`. The question-bank changes were integrated separately; the former learning-step and curriculum/path changes are not part of this release.

## Content and identity checks

- 29 existing English article routes retained, 22 new companion articles. The library expands from 29 to 51 entries; 17 materially shortened parent articles directly lead to new companions, and every new route is reachable from an existing route.
- Titles/summaries update to reflect the narrower parent purpose; original tags remain searchable, category, level, duration, order, source and existing identifiers stay unchanged. The current B2 concept annotation is preserved. The reported-speech tag remains on its parent route, and Split Part 3/email project links point directly to their companions.
- The original source review separates reading/evidence, sentence choices, writing drafts, model answers and practice rather than deleting similarly worded lessons. Reviewed representative parent/companion examples for continuity: B1 notice dates and email, B2 claim-evidence proposal, B3 reported speech timeline, B4 line-graph values and percentage-point calculations, and B5 practice bundle. These are practice materials and internal rubrics, not claims of official IELTS scores.
- The 2026 IELTS delivery notice and British Council timing guidance were checked against their linked official sources. Paper-test timing is identified as historical; local test-centre confirmation remains necessary. Other external links were inventoried but not all network-validated.
- Every English article parsed and rendered using the existing Markdown parser, all internal article routes resolve and six referenced chart SVGs exist. This is a parser/source check, not an interactive browser screenshot test.

## Disposable source upgrade

Emitted full seed SQL from the baseline and candidate to disposable local files, never connected D1. With synthetic state on all 3,882 cards, 416 path lessons, 447 step lessons, three exams and answers, and one review event, upgrade preserved all history and all nonarticle source rows. Article identities grew from 306 to 328 globally: 29 changed EN bodies, 12 summary and 8 title changes, one additive tag change; 22 new IDs. All previous IDs, times and non-text metadata retained. Question IDs/payloads and existing concept relations unchanged. Foreign keys clean; exact seed replay caused zero SQLite mutations. Production publishing is a separate operation and was not performed.
