// Real Worker routes on local workerd D1, with the full content seed plus synthetic learner rows.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, readdirSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { DatabaseSync } from 'node:sqlite'
import { after, before, test } from 'node:test'
import { build } from 'esbuild'
import { Miniflare, convertV4MiniflareOptions } from 'miniflare'

const root = join(import.meta.dirname, '..')
const migrations = readdirSync(join(root, 'migrations')).filter((f) => f.endsWith('.sql')).sort()
  .map((f) => readFileSync(join(root, 'migrations', f), 'utf8'))
const servers = []
let script, source, order, backup

async function target() {
  const mf = new Miniflare(convertV4MiniflareOptions({
    host: '127.0.0.1', cf: false, telemetry: { enabled: false }, modules: true, script,
    compatibilityDate: '2026-11-01', compatibilityFlags: ['nodejs_compat'],
    d1Databases: ['DB'], bindings: { APP_TOKEN: 'synthetic', KNOWLEDGE_CONTENT_POLICY: 'off' },
  }))
  servers.push(mf)
  const db = await mf.getD1Database('DB')
  for (const sql of migrations) await db.prepare(sql).run()
  const call = async (path, body) => {
    const r = await mf.dispatchFetch('http://localhost/api/' + path, {
      method: body ? 'POST' : 'GET', headers: { authorization: 'Bearer synthetic', 'content-type': 'application/json' },
      ...(body ? { body: JSON.stringify(body) } : {}),
    })
    return { status: r.status, json: await r.json() }
  }
  const count = async (table) => (await db.prepare(`SELECT count(*) n FROM ${table}`).first()).n
  return { db, call, count }
}

const read = (db, tables) => Object.fromEntries(tables.map((t) => [t, db.prepare(`SELECT * FROM ${t}`).all().map((r) => ({ ...r }))]))
const size = (tables) => Object.values(tables).reduce((n, rows) => n + rows.length, 0)

before(async () => {
  const dir = mkdtempSync(join(tmpdir(), 'backup-restore-'))
  try {
    execFileSync(process.execPath, ['scripts/seed.mjs', '--emit-sql', join(dir, 'seed.sql')], { cwd: root, stdio: 'ignore' })
    source = new DatabaseSync(':memory:')
    source.exec('PRAGMA foreign_keys=ON')
    for (const sql of migrations) source.exec(sql)
    source.exec(readFileSync(join(dir, 'seed.sql'), 'utf8'))
  } finally { rmSync(dir, { recursive: true, force: true }) }
  source.exec(`
    INSERT INTO card_state SELECT id, 100, 2, 1, 0, '{"stability":1.5}', 1 FROM cards LIMIT 500;
    INSERT INTO review_log (card_id, rating, prev_state, next_due, revlog, reviewed_at) SELECT id, 3, 0, 100, '{}', 1 FROM cards LIMIT 500;
    INSERT INTO lesson_progress (lesson_id, status, updated_at) SELECT id, 'learning', 1 FROM lessons LIMIT 50;
    INSERT INTO learn_progress (lesson_id, step, updated_at) SELECT id, 2, 1 FROM learn_lessons LIMIT 50;
    INSERT INTO practice_attempts (lesson_id, response, reflection, created_at)
      SELECT id, 'Trả lời "thử" 你好 🙂' || char(10) || 'dòng 2', '', 1 FROM learn_lessons LIMIT 50;
    INSERT INTO exams (id, track_id, mode, title, question_ids, started_at, score) SELECT 'exam', track_id, 'short', 'Synthetic', json_array(id), 1, 0.5 FROM questions LIMIT 1;
    INSERT INTO exam_answers (exam_id, question_id, response, score) SELECT 'exam', id, '[0]', 0.5 FROM questions WHERE id = (SELECT question_ids ->> '$[0]' FROM exams);
    INSERT INTO notes (id, body, created_at, updated_at) VALUES ('note', '${'x'.repeat(200_000)}', 1, 1);
    INSERT INTO settings (key, value) VALUES ('theme', 'dark'), ('ai_key_groq', 'encrypted');
  `)
  script = (await build({
    entryPoints: [join(root, 'worker/index.ts')], bundle: true, format: 'esm', write: false,
    external: ['node:*', 'cloudflare:*'], logLevel: 'error',
  })).outputFiles[0].text
})
after(() => Promise.all(servers.map((mf) => mf.dispose())))

test('a full-size backup restores every row, then refuses to replace it', async () => {
  const { db, call, count } = await target()
  const empty = await call('export')
  assert.equal(empty.status, 200)
  order = Object.keys(empty.json.tables)
  assert.equal(size(empty.json.tables), 0)

  const tables = read(source, order)
  tables.settings = tables.settings.filter((r) => r.key === 'theme')
  backup = { version: 1, tables }
  assert.ok(size(tables) > 10_000 && JSON.stringify(backup).length > 10_000_000)
  // A key set up on the target before restoring is not learner data and must survive.
  await db.prepare("INSERT INTO settings (key, value) VALUES ('ai_key_groq', 'target')").run()
  const restored = await call('import', { ...backup, tables: { ...tables, settings: [...tables.settings, { key: 'ai_key_groq', value: 'forged' }] } })
  assert.deepEqual(restored, { status: 200, json: { rows: size(tables), missing_tables: [], semantic_reset: false } })
  assert.equal((await db.prepare("SELECT value FROM settings WHERE key = 'ai_key_groq'").first()).value, 'target')

  const again = await call('export')
  const sorted = (t) => Object.fromEntries(Object.entries(t).map(([name, rows]) => [name, rows.map((r) => JSON.stringify(r)).sort()]))
  assert.deepEqual(sorted(again.json.tables), sorted(tables))
  assert.deepEqual((await db.prepare('PRAGMA foreign_key_check').all()).results, [])
  for (const t of ['lesson_step_documents', 'lesson_step_fts']) assert.equal(await count(t), source.prepare(`SELECT count(*) n FROM ${t}`).get().n, t)

  // The old import replaced parents here and cascaded away answers written after the backup.
  await db.prepare("INSERT INTO practice_attempts (lesson_id, response, created_at) SELECT id, 'later', 2 FROM learn_lessons LIMIT 1").run()
  const refused = await call('import', backup)
  assert.equal(refused.status, 409)
  assert.match(refused.json.error, /practice_attempts/)
  assert.equal(await count('practice_attempts'), tables.practice_attempts.length + 1)
})

test('every migrated table is backed up after its parents, or excluded by name', () => {
  const all = source.prepare("SELECT name FROM sqlite_schema WHERE type = 'table' AND name NOT LIKE 'sqlite_%' AND name NOT GLOB '*_fts*'").all().map((r) => r.name)
  assert.deepEqual(all.filter((t) => !order.includes(t)).sort(), ['ai_log', 'lesson_step_documents'])
  for (const t of order) {
    for (const fk of source.prepare(`PRAGMA foreign_key_list(${t})`).all()) {
      assert.ok(fk.table === t || order.indexOf(fk.table) < order.indexOf(t), `${t} must follow ${fk.table}`)
    }
  }
})

test('a bad or older file never leaves a partial restore', async () => {
  const { call, count } = await target()
  const row = (t) => backup.tables[t][0]
  const tables = { tracks: backup.tables.tracks, learn_lessons: [row('learn_lessons')] }
  const orphan = { ...row('practice_attempts'), lesson_id: 'missing' }
  for (const [body, status] of [
    [{}, 400],
    [{ tables: { ...tables, surprise: [] } }, 400],
    [{ tables: { ...tables, notes: {} } }, 400],
    [{ tables: { ...tables, notes: [null] } }, 400],
    [{ tables: { ...tables, notes: [{ 'id) SELECT 1 --': 'x' }] } }, 400],
    [{ tables: { ...tables, notes: [{ id: { nested: true } }] } }, 400],
    [{ tables: { ...tables, practice_attempts: [orphan] } }, 500],
  ]) {
    assert.equal((await call('import', body)).status, status)
    assert.equal(await count('tracks'), 0)
  }
  const older = await call('import', { tables })
  assert.equal(older.status, 200)
  assert.ok(older.json.missing_tables.includes('practice_attempts'))
})

test('a write landing between the empty check and the restore aborts the restore', async () => {
  const { db, count } = await target()
  const bundle = await build({ entryPoints: [join(root, 'worker/backup.ts')], bundle: true, format: 'esm', write: false })
  const { importBackup } = await import('data:text/javascript;base64,' + Buffer.from(bundle.outputFiles[0].text).toString('base64'))
  const row = backup.tables.tracks[0]
  const racing = {
    prepare: (sql) => db.prepare(sql),
    batch: async (statements) => {
      await db.prepare("INSERT INTO tracks (id, kind, name, created_at) VALUES ('other', 'tech', 'Other', 1)").run()
      return db.batch(statements)
    },
  }
  await assert.rejects(importBackup(racing, { tables: { tracks: [row] } }, false), /NOT NULL constraint failed: settings.value/)
  assert.equal(await count('tracks'), 1)
  assert.equal(await count('settings'), 0)
})
