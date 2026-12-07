# Verified main release — 2026-12-07

This release deploys the already committed `main` snapshot `990374c` after the
last successful deployment workflow at `7902cb2`. It contains the committed
knowledge graph/review flow, safe image previews and imports, D1 quota/write
resilience, scoped assessments, and the approved AI card identity migration.
It does not include the large uncommitted worktree content currently being
reviewed.

## Verification on a clean checkout

- `npm ci`
- `npm run validate`
- `npm run typecheck`
- `npm run test:brain`: 65 passed
- `python3 tests/question-retirement.py`: passed
- seed replay plus `tests/seed-write-budget.py`: passed; 0 mutations on an
  identical replay, no production database contacted
- `npm run build`
- `npm audit --omit=dev`: 0 production dependency vulnerabilities
- `npm run db:migrate:local`: migrations 0001–0018 applied to an isolated local
  D1 database

The source snapshot has four pending production migrations (0015–0018). Before
release, Wrangler reported 0 rows written in the last 24 hours for both D1
databases. A fresh 6.04 MB export of the 39 non-virtual base tables is stored
outside Git at `%TEMP%\learning_os-backup-before-20261207-deploy.sql`.

The push workflow applies migrations and deploys the Worker. `seed_content` is
false for this release, so it does not synchronize curriculum or run a full
content seed. Migration 0018 performs only the separately approved AI card
moves/retirements and preserves card IDs and SRS history.

## Production verification

GitHub Actions [run #42](https://github.com/duan-n2d/learning-os/actions/runs/47744018267)
completed successfully: both `check` and `deploy` passed. The deployment
created Worker version `44e74202-4673-4cbc-a3e0-cc573efd9a9b`; the remote
migration list now reports no pending migrations. The seed step was skipped.

Read-only live checks returned `/api/health` `{ "ok": true }`, and the HTML
references the same JS/CSS asset names as the clean build; both assets return
HTTP 200. This receipt records production verification without synchronizing
curriculum content.
