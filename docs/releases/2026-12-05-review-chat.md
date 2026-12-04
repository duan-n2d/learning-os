# Review chat controls

On the review screen, the floating AI chat launcher could cover the rating's next-review date on a narrow viewport. The launcher now appears as **Hỏi AI** in the top bar, including loading, error and empty states. Opening chat still loads its component on demand.

Review shortcuts now yield Space/Enter to focused buttons and links, and pause while the chat dialog is open. Pressing a rating digit on the chat's Close button no longer rates the card behind it. Closing chat restores the review shortcuts.

This release changes three UI files only, plus the regression test, its three static card fixtures and this release record. Content, content IDs, migrations and seed logic are identical to base `aa9da7e2a780ac7060c8a23a4f2b70cb8046ef28`. Pending curriculum, card migrations, duplicate-resolution proposals and QA image collections are excluded. Existing production content remains available; this release does not certify unfinished tracks.

Validation before publication:

- `npm run validate`, `npm run content:check`, `npm run typecheck`, `npm run build`.
- `python tests/question-retirement.py`: two tests.
- `npm run test:performance`: eight cache tests plus SQLite result/pagination checks. These are correctness checks, not a claim of improved latency from this UI change.
- `tests/review-chat-layout.py`: the actual release React source, three card fixtures, five viewports, light/dark themes (30 cases), rating hit tests and chat reopen; two cases additionally exercise native keyboard activation and isolation of background rating shortcuts.

Browser test example (Playwright and Chromium required):

```sh
python tests/review-chat-layout.py --url http://127.0.0.1:4193 --output /tmp/review-chat.json
```

All API requests in this test are intercepted. No real rating, chat message or AI request is sent. The fixtures are test data, not seed input. Desktop Chromium emulates viewports; physical mobile keyboards, safe areas and assistive technology remain outside this check.

The existing main-branch workflow checks, migrates, seeds and deploys. Its seed input is unchanged in this release. A fresh private D1 export was taken before publication; no database export, credentials or QA image collection is committed.
