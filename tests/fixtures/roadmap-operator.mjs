import { readFileSync } from 'node:fs'
import { loadMain } from './roadmap-main.mjs'

export const migration = readFileSync(new URL(
  '../../scripts/data-ai-roadmap/migrations/0030_roadmap_receipt.sql', import.meta.url), 'utf8')

export async function migratedMain(db) {
  const names = await loadMain(db)
  // Match the locked Wrangler getCreateMigrationsTableQuery. Only in this fixture.
  await db.prepare(`CREATE TABLE IF NOT EXISTS "d1_migrations"(
		id         INTEGER PRIMARY KEY AUTOINCREMENT,
		name       TEXT UNIQUE,
		applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
);`).run()
  await db.prepare('INSERT INTO d1_migrations (name) SELECT value FROM json_each(?)')
    .bind(JSON.stringify(names)).run()
}
