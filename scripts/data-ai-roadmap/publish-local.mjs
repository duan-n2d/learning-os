import { Miniflare, convertV4MiniflareOptions } from 'miniflare'
import { admit, readCandidate } from './release.mjs'

// Reserve the namespace as well as the FK owner. A primary key can already
// belong to another track. content_concepts has no FK to the content itself.
const scopes = {
  tracks: "id = 'data-ai-roadmap'",
  chapters: "track_id = 'data-ai-roadmap' OR id GLOB 'data-ai-roadmap--*'",
  lessons: "track_id = 'data-ai-roadmap' OR id GLOB 'data-ai-roadmap--*'",
  articles: "track_id = 'data-ai-roadmap' OR id GLOB 'data-ai-roadmap/*'",
  content_concepts: `(content_type = 'lesson' AND content_id GLOB 'data-ai-roadmap--*')
    OR (content_type = 'article' AND content_id GLOB 'data-ai-roadmap/*')`,
  roadmap_local_receipt: "track_id = 'data-ai-roadmap'",
}

// One bound JSON array per table. EXCEPT compares the entire projection
// (including nulls, JSON text and timestamps). Unique keys + counts rule out extras.
function projection(table, records) {
  const columns = Object.keys(records[0])
  const fields = columns.map(name => `value ->> '$.${name}'`)
  const expected = `SELECT ${fields} FROM json_each(?)`
  const actual = `FROM ${table} WHERE ${scopes[table]}`
  const count = `(SELECT count(*) ${actual})`
  const matches = `${count} = ${records.length} AND NOT EXISTS (
    ${expected} EXCEPT SELECT ${columns} ${actual}
  )`
  return {
    table, empty: `${count} = 0`, matches, data: JSON.stringify(records),
    insert: `INSERT INTO ${table} (${columns}) ${expected}`,
  }
}

// SQLite RAISE is trigger-only. CASE is lazy and malformed JSON aborts the
// statement (and thus the D1 batch) if a guard no longer holds.
const guard = condition => `SELECT CASE WHEN (${condition}) THEN 1 ELSE json('conflict') END AS ok`

async function publish(db, approval, candidate) {
  const { rows, concepts, receipt } = admit(approval, candidate)
  const targets = Object.entries({ ...rows, roadmap_local_receipt: [receipt] })
    .map(([table, records]) => projection(table, records))

  // created_at is historical, never part of authored concept metadata.
  const dependencies = concepts.map(row => ({
    id: row.id,
    condition: `EXISTS (SELECT 1 FROM concepts WHERE ${Object.keys(row).map(k => k + ' IS ?').join(' AND ')})`,
    params: Object.values(row),
  }))
  let queries = 0
  async function batch(statements) {
    queries += statements.length
    if (queries > 1000) throw Error('D1 statement budget exceeded')
    return db.batch(statements)
  }

  // One read snapshot for diagnostics and replay. Never trust a receipt alone.
  const state = await batch([
    ...dependencies.map(d => db.prepare(`SELECT ${d.condition} AS ok`).bind(...d.params)),
    ...targets.map(t => db.prepare(`SELECT ${t.empty} AS vacant, ${t.matches} AS ok`).bind(t.data)),
  ])
  for (const [i, d] of dependencies.entries()) {
    if (!state[i].results[0].ok) throw Error('Missing or conflicting shared concept: ' + d.id)
  }
  const observed = state.slice(dependencies.length).map(result => result.results[0])
  if (observed.every(row => row.ok)) return { status: 'replay', queries, changes: 0, receipt }
  if (!observed.every(row => row.vacant)) {
    throw Error('Conflicting or incomplete roadmap content or receipt')
  }

  // Repeat *all* preconditions inside the sole write batch to close the gap
  // after preflight. Plain INSERTs only. Check persisted values before commit.
  const checkConcepts = () => dependencies.map(d => db.prepare(guard(d.condition)).bind(...d.params))
  const result = await batch([
    ...checkConcepts(),
    ...targets.map(t => db.prepare(guard(t.empty))),
    ...targets.map(t => db.prepare(t.insert).bind(t.data)),
    ...targets.map(t => db.prepare(guard(t.matches)).bind(t.data)),
    ...checkConcepts(),
  ])
  const changes = result.reduce((n, r) => n + r.meta.changes, 0)
  return { status: 'installed', queries, changes, receipt }
}

// No external DB parameter, persistence option, route, Wrangler config or env.
// Provision the bookkeeping table in the disposable sandbox only.
export async function openSandbox() {
  const mf = new Miniflare(convertV4MiniflareOptions({
    host: '127.0.0.1', cf: false, enableDevRegistry: false, telemetry: { enabled: false },
    name: 'roadmap-local', compatibilityDate: '2026-01-01', d1Databases: ['DB'],
    modules: true, script: 'export default {fetch(){return new Response(null,{status:404})}}',
  }))
  try {
    const db = await mf.getD1Database('DB')
    await db.prepare(`CREATE TABLE roadmap_local_receipt (
      track_id TEXT PRIMARY KEY, version INTEGER NOT NULL, revision TEXT NOT NULL,
      manifest_sha256 TEXT NOT NULL, source_sha256 TEXT NOT NULL
    )`).run()
    return {
      db,
      publish: (approval, candidate = readCandidate()) => publish(db, approval, candidate),
      dispose: () => mf.dispose(),
    }
  } catch (error) {
    await mf.dispose()
    throw error
  }
}
