# French library overlap review

## Scope

- Reviewed all 61 current library articles after splitting 19 long articles into primary and continuation pages.
- Removed the repeated generated sentence `Các mục giữ số thứ tự của chuỗi để đối chiếu.` from each of the 19 continuation pages. It was editorial scaffolding, not source teaching content.
- Replaced the generic continuation link label in the 19 primary pages with the corresponding continuation title so the link text identifies its destination.
- Updated `practice/runtime-evidence/library-split-map.json` with current hashes, word counts, and editorial notes.

## Checks

- `check_library_split.py`: passed. All 19 original normalized sources reconstruct; teaching text removed=0; original article IDs removed=0; repeated original parts=0; 61 articles remain within 400–900 words.
- Exact normalized paragraph scan over all 61 articles (paragraphs of at least 10 words): 0 repeated groups after cleanup.
- `check_library_render.py`: passed for all 61 articles in desktop, mobile, and dark modes (183 render states); no page errors or overflow; no broken images reported.
- `check_current_render.py`: passed for all current learn and library sources, including 16 lessons / 246 diagram states and all 61 articles / 183 render states.
- `npm run validate` and `npm run content:check`: passed; content check reports 0 exact duplicate article groups.

## Limits and remaining review

- Exact paragraph and exact-article checks do not establish semantic uniqueness. The lexical similarity scan produced candidate article pairs; title/summary review indicates some are deliberately paired as explanation and practice, but this is not a full manual reread of every candidate body.
- This cleanup removes repeated editorial scaffolding while preserving the original instructional text and article IDs. It does not claim the French content has received a complete linguistic fact-check in this pass.
- FR still has one probable overlap between writing questions Q1 and Q5 awaiting the user's previously requested decision. No question stem or ID was changed in this pass.
- No seed or deployment was performed.

## 2026-12-06 follow-up semantic article review

The current 61-article scan found two pairs above the 0.16 triage threshold. Both
pairs were read in full; they are continuation/practice pages with different
learning targets, not duplicate lessons. The decisions and scope evidence are in
[`library-similarity-review.md`](library-similarity-review.md). The refreshed scan
found zero repeated normalized paragraphs of 160 characters or more.

A spacing-only copyedit corrected 208 missing spaces in 42 library articles. It did
not change article slugs, card fronts, question stems, answers, or learning targets.
The earlier exact split receipt is preserved as a historical check; the refreshed
`check_library_split.py` verifies current page/section hashes, boundaries, links,
word ranges, and current reconstruction. Fresh browser evidence covers all 61
articles in desktop/mobile/dark mode (183 states) and all 16 diagrams (246 states).
