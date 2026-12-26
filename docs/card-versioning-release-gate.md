# Flashcard identity and retirement: release diagnostic

**Status: proposed design, not implemented.** This diagnostic documents behavior observed in the seed generator and scheduling functions at main revision `3afa8b1`. It does not approve bulk curriculum retirement or a production seed. Existing independent SRS schedules and review history must remain separate.

## Reproduce locally

From an installed checkout with Node.js 24 and the dependencies in the committed lockfile:

```sh
npm ci
node tests/card-version-diagnostic.mjs
```

The script uses a temporary source tree, one synthetic deck/card, actual seed SQL generation, the migrations, the real bundled `buildQueue` and `reviewCard` functions, and an in-memory SQLite adapter. It does not use Wrangler, a remote database, production learner data or credentials. No source content in the checkout is edited. Generated SQL and worker bundles are temporary. This is intentionally **not a passing release gate**: the reproduction assertions expect known unsafe behavior, and a future fix should replace them with positive regression assertions. A zero exit code means the documented observations were reproduced.

| Case | Observed result |
|---|---|
| Example-only edit | Same card ID and actual FSRS/review history retained. |
| Material answer edit, same ID | Stored answer changes under the previous schedule. |
| Same pinned ID, new front | Stored front remains old despite the changed source. |
| Static retirement mapping deployed before seeding | Old card disappears from the revised queue before the new card exists. |
| Versioned replacement seeded | Both queue versions show only the new card with new front/back and fresh scheduling; old state/history remain exact; replay writes zero rows; the revised worker rejects direct review of the archived ID with 409. |
| Roll back to old worker after replacement | Direct review of archived ID succeeds and changes historical schedule. |

The last two cases explain why merely adding a new override and retirement entry is insufficient. The old runtime also guards reset/delete through its own static manifest, so a new retirement cannot rely on those older handlers for history protection. The synthetic fixture confirms direct review behavior; old delete/reset risk is derived from source, not executed against production.

## Proposed staged contract

1. Preserve an explicit revision identity separate from the reviewed duplicate-card mapping. Same-objective example-only edits may retain identity after review. A material change needs a new independent card ID and a verified predecessor; do not infer equivalence or merge schedules from wording.
2. Validate exact source owner, track, deck, old and new front/back/answer-bearing fields, immutable revision identity, and collision-free mapping. Preserve historical payload, state and review log. Do not auto-transfer mastery or overwrite unrelated user cards.
3. Introduce a durable database retirement ledger. Create a verified replacement inactive, then activate it and archive its predecessor atomically. New code before activation must keep the predecessor available. A partially applied or interrupted seed must not hide the predecessor, expose duplicates or erase history.
4. Protect archived content, state and review logs at the database boundary from stale writes, resets, direct deletes and cascades, and reject stale reviews with a clear 409 in compatible workers. Older workers must fail closed rather than silently mutate history; document the minimum rollback revision and test the actual rollback against historical rows. A previous seed must not rewrite archived payloads.
5. Require successful populated disposable upgrade and replay before integrating any legacy material edits. Cover absent replacement, wrong deck/track/source, colliding IDs, interruption before/after activation, stale queued grade race, rollback old worker, reset/delete, unchanged history and rendered front/back, exact active queue, independent new schedule, replay zero writes and no foreign-key errors. Exercise actual endpoints as well as SQL. Test every changed curriculum payload in the reviewed release manifest.

No database schema, runtime, content or deployment configuration is changed by this diagnostic. Do not close legacy material-edit PRs or publish new card versions based on this evidence alone.
