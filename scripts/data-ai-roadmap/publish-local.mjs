import { Miniflare, convertV4MiniflareOptions } from 'miniflare'
import { admit, readCandidate } from './release.mjs'
import { guard, projection } from './guards.mjs'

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
export async function openDisposable() {
  const mf = new Miniflare(convertV4MiniflareOptions({
    host: '127.0.0.1', cf: false, enableDevRegistry: false, telemetry: { enabled: false },
    name: 'roadmap-local', compatibilityDate: '2026-01-01', d1Databases: ['DB'],
    modules: true, script: 'export default {fetch(){return new Response(null,{status:404})}}',
  }))
  try {
    const db = await mf.getD1Database('DB')
    return { db, dispose: () => mf.dispose() }
  } catch (error) {
    await mf.dispose()
    throw error
  }
}

// Provision the bookkeeping table in the disposable sandbox only.
export async function openSandbox() {
  const { db, dispose } = await openDisposable()
  try {
    await db.prepare(`CREATE TABLE roadmap_local_receipt (
      track_id TEXT PRIMARY KEY, version INTEGER NOT NULL, revision TEXT NOT NULL,
      manifest_sha256 TEXT NOT NULL, source_sha256 TEXT NOT NULL
    )`).run()
    return {
      db,
      publish: (approval, candidate = readCandidate()) => publish(db, approval, candidate),
      dispose,
    }
  } catch (error) {
    await dispose()
    throw error
  }
}
