# Step-lesson identity and release safety: design note

## Reproduced on 3afa8b1

The seed generator updates `learn_lessons.data` under the track/slug ID. The progress handler persists the maximum index and does not version checklist positions or quiz scores. A synthetic eight-step fixture at index 7, checked [0], quiz score 80 resumes a different step after shrinking and reordering to five steps. A valid progress PUT of index 4 still leaves index 7. The UI clamps this to index 4, not the original semantic step; its summary can show 8/5. The old checklist tick and score are now associated with different material. The diagnostic extracts the actual seed upsert and worker progress SQL; it checks equivalent read results, not a running browser or Worker.

## Smallest safe staged release

1. Never replace a learned lesson's ordered semantics under its old ID. Distinguish independent explicit revision slugs (e.g. lesson-x-v2), preserving the former slug, payload, progress and practice attempts. Do not redirect old bookmarks automatically. Add a link to the new version, not a progress transfer.
2. Retain historical source YAML and explicitly protect historical IDs in the full seed. Old runtime can access old and new IDs, but old **full seed** deletes missing revisions and cascades both progress and attempts. Protect against destructive rollback seed: either a durable schema guard covering protected IDs or prohibit rollback seed and enforce a verified version-aware seed floor. Do not rely on a README warning alone.
3. Archive rather than delete for normal listing/search and planning; explicit old URL stays valid. Active-only navigation and search need verification, as do old concept links and month plans. Do not hide old URLs or lose practice history. Validate UI for old bookmarks, a new revision without prior checked/quiz, and list/search/next lesson.
4. Keep migration additive and prepare it before content publication. Guard the exact previously seeded payload and require a manifest with old/new IDs and payloads, old runtime rollback behavior, safe old content replay, active/archived state, no cascade, and zero re-application changes. A broad database trigger that rejects all edits would block legitimate reviewed prose and could cause a partial seed; do not deploy it blindly.
5. Independently verified prose-only corrections are a separate controlled case. The old Chinese/German PRs contain changed ordered objectives and grades, so cannot be bulk-applied as prose.

## Local diagnostic

From the isolated checkout, generate an offline SQL seed; run tests/lesson-version-design.py with its path. It proves the current failure, then demonstrates independent revision IDs maintain the old bookmark payload, raw progress row and attempts, accept new progress, and replay with zero writes/FK errors. Finally it reproduces deletion/cascade under old seed pruning, which is the unresolved release blocker. No remote seed, production rows, or user data were used. Actual browser resume and Worker GET/PUT integration must pass before a release implementation.
