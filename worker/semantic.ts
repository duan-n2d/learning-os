import { consumeQuota } from './util'
import { isD1QuotaError } from './storage-pressure'
import { Hono } from 'hono'
import { bodyLimit } from 'hono/body-limit'
import type { KnowledgeHit } from '../shared/knowledge'
import { type Env, HttpError, dayStart, uid } from './util'
import { CONTENT_POLICY_VERSION } from '../shared/content-safety'

export const EMBEDDING_MODEL = '@cf/baai/bge-m3'
export const EMBEDDING_DIMENSIONS = 1024
export const semanticApi = new Hono<{ Bindings: Env }>()
semanticApi.use('/knowledge/semantic/*', bodyLimit({ maxSize: 2000 }))
const namespace = (env: Env) => env.KNOWLEDGE_VECTOR_NAMESPACE || 'personal-bge-m3-v1'
function encodeProbe(values: number[]) {
  const floats = new Float32Array(values)
  if (!floats.every(Number.isFinite)) throw Error('Invalid probe')
  return btoa(String.fromCharCode(...new Uint8Array(floats.buffer)))
}
function decodeProbe(value: string): number[] {
  const bytes = Uint8Array.from(atob(value), (c) => c.charCodeAt(0))
  if (bytes.byteLength !== EMBEDDING_DIMENSIONS * 4) throw Error('Invalid probe dimensions')
  return Array.from(new Float32Array(bytes.buffer))
}
export async function semanticEnabled(env: Env) {
  return (await env.DB.prepare("SELECT value FROM settings WHERE key='knowledge_semantic_enabled'").first<{ value: string }>())?.value === 'true'
}
export async function bounded<T>(promise: Promise<T>, ms: number): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | undefined
  try { return await Promise.race([promise, new Promise<never>((_, reject) => { timer = setTimeout(() => reject(new Error('semantic timeout')), ms) })]) }
  finally { if (timer) clearTimeout(timer) }
}

async function embed(env: Env, texts: string[], task: string, ms: number): Promise<number[][]> {
  if (!env.AI) throw Error('Embedding binding unavailable')
  if (task === 'embedding_index') {
    const key = `embedding-chars:${dayStart(env)}`, size = texts.reduce((n, text) => n + text.length, 0)
    const counter = await env.DB.prepare(`INSERT INTO chat_rate_limits(bucket,requests,updated_at) SELECT ?1,?2,?3 WHERE ?2<=2000000
      ON CONFLICT(bucket) DO UPDATE SET requests=requests+?2,updated_at=?3 WHERE requests+?2<=2000000 RETURNING requests`).bind(key, size, Date.now()).first<{ requests: number }>()
    if (!counter) throw Error('Daily embedding character allowance exhausted')
  }
  const started = Date.now()
  let ok = false
  try {
    const out = await bounded(env.AI.run(EMBEDDING_MODEL, { text: texts }), ms) as { data?: number[][] }
    if (!Array.isArray(out.data) || out.data.length !== texts.length || out.data.some((v) => !Array.isArray(v) || v.length !== EMBEDDING_DIMENSIONS || !v.every(Number.isFinite))) throw Error('Invalid embedding dimensions')
    ok = true
    return out.data
  } finally {
    // No source body, query, endpoint or credential is logged.
    await env.DB.prepare('INSERT INTO ai_log(task,provider,model,ok,ms,error,created_at) VALUES (?1,?2,?3,?4,?5,?6,?7)').bind(task, 'workers', EMBEDDING_MODEL, Number(ok), Date.now() - started, ok ? null : 'Embedding unavailable or invalid', Date.now()).run()
  }
}

/** Add to the same transaction as a source edit/deletion. No cloud call on this path. */
export function vectorChangeStatement(env: Env, sourceId: string): D1PreparedStatement {
  const now = Date.now()
  return env.DB.prepare(`INSERT INTO knowledge_vector_jobs(source_id,state,updated_at)
    SELECT ?1,'queued',?2 WHERE EXISTS(SELECT 1 FROM settings WHERE key='knowledge_semantic_enabled' AND value='true')
      OR EXISTS(SELECT 1 FROM knowledge_vector_jobs WHERE source_id=?1)
      OR EXISTS(SELECT 1 FROM knowledge_vector_ids WHERE source_id=?1)
    ON CONFLICT(source_id) DO UPDATE SET generation=generation+1,
      state=CASE WHEN state='indexing' AND lease_until>?2 THEN 'indexing' ELSE 'queued' END,
      failures=0,next_attempt_at=0,updated_at=?2`).bind(sourceId, now)
}

export async function nudgeSemantic(env: Env, sourceId: string) {
  if (!env.KNOWLEDGE_QUEUE) return
  const row = await env.DB.prepare("SELECT source_id FROM knowledge_vector_jobs WHERE source_id=?1 AND state='queued'").bind(sourceId).first()
  if (row) { try { await env.KNOWLEDGE_QUEUE.send({ vector_source_id: sourceId }) } catch { /* The recovery cron dispatches the durable job. */ } }
}

async function queueAll(env: Env) {
  const ids = (await env.DB.prepare('SELECT id FROM knowledge_sources UNION SELECT source_id AS id FROM knowledge_vector_ids').all<{ id: string }>()).results
  for (let i = 0; i < ids.length; i += 40) await env.DB.batch(ids.slice(i, i + 40).map((r) => vectorChangeStatement(env, r.id)))
  await env.DB.prepare('UPDATE knowledge_vector_jobs SET indexed_revision=0,visible_revision=0,probe_vector=CASE WHEN ?1=1 THEN probe_vector ELSE NULL END').bind(Number(await semanticEnabled(env))).run()
  await recoverSemantic(env, 1000)
}

semanticApi.get('/knowledge/semantic/status', async (c) => {
  const counts = (await c.env.DB.prepare('SELECT state,count(*) AS n FROM knowledge_vector_jobs GROUP BY state').all<{ state: string; n: number }>()).results
  const value = (state: string) => counts.find((r) => r.state === state)?.n ?? 0
  const sources = (await c.env.DB.prepare('SELECT count(*) AS n FROM knowledge_sources').first<{ n: number }>())?.n ?? 0
  const enabled = await semanticEnabled(c.env)
  const ready = (await c.env.DB.prepare('SELECT count(*) AS n FROM knowledge_vector_jobs j JOIN knowledge_sources s ON s.id=j.source_id AND s.revision=j.visible_revision').first<{ n: number }>())?.n ?? 0
  return c.json({ enabled, available: !!c.env.AI && !!c.env.KNOWLEDGE_VECTORS && !!c.env.KNOWLEDGE_QUEUE, model: EMBEDDING_MODEL,
    cleanup_available: !!c.env.KNOWLEDGE_VECTORS && !!c.env.KNOWLEDGE_QUEUE,
    ready: enabled ? ready : 0, queued: value('queued') + value('indexing'), failed: value('failed'), sources })
})
semanticApi.post('/knowledge/semantic/settings', async (c) => {
  let b: { enabled?: unknown; confirm_cloud?: unknown } | null
  try { b = await c.req.json() } catch { throw new HttpError(400, 'JSON không hợp lệ.') }
  if (!b || typeof b.enabled !== 'boolean') throw new HttpError(400, 'Cần chọn bật hoặc tắt tìm kiếm ngữ nghĩa.')
  if (b.enabled && b.confirm_cloud !== true) throw new HttpError(400, 'Cần xác nhận gửi nguồn cá nhân tới dịch vụ embedding cloud.')
  if (b.enabled && (!c.env.AI || !c.env.KNOWLEDGE_VECTORS || !c.env.KNOWLEDGE_QUEUE)) throw new HttpError(503, 'Backend chưa có đủ dịch vụ lập chỉ mục ngữ nghĩa.')
  const applied = await c.env.DB.prepare("SELECT value FROM settings WHERE key='knowledge_semantic_applied'").first<{ value: string }>()
  if (await semanticEnabled(c.env) === b.enabled && applied?.value === String(b.enabled)) return c.json({ enabled: b.enabled })
  await c.env.DB.prepare("INSERT INTO settings(key,value) VALUES ('knowledge_semantic_enabled',?1) ON CONFLICT(key) DO UPDATE SET value=?1 WHERE value IS NOT excluded.value").bind(String(b.enabled)).run()
  await queueAll(c.env)
  // Mark only a completed transition. Retrying a partially failed transition still repairs jobs.
  await c.env.DB.prepare("INSERT INTO settings(key,value) VALUES ('knowledge_semantic_applied',?1) ON CONFLICT(key) DO UPDATE SET value=excluded.value WHERE value IS NOT excluded.value").bind(String(b.enabled)).run()
  return c.json({ enabled: b.enabled })
})
semanticApi.post('/knowledge/semantic/reindex', async (c) => {
  if (!c.env.KNOWLEDGE_VECTORS || !c.env.KNOWLEDGE_QUEUE || (await semanticEnabled(c.env) && !c.env.AI)) throw new HttpError(503, 'Dịch vụ lập chỉ mục chưa khả dụng.')
  await queueAll(c.env)
  return c.json({ queued: true })
})
semanticApi.post('/knowledge/semantic/retry', async (c) => {
  if (!c.env.KNOWLEDGE_VECTORS || !c.env.KNOWLEDGE_QUEUE) throw new HttpError(503, 'Dịch vụ lập chỉ mục chưa khả dụng.')
  await c.env.DB.prepare("UPDATE knowledge_vector_jobs SET state='queued',failures=0,next_attempt_at=0,lease_token=NULL,lease_until=0,updated_at=?1 WHERE state='failed'").bind(Date.now()).run()
  await recoverSemantic(c.env, 1000)
  return c.json({ queued: true })
})

/** Fuse ranks rather than comparing incompatible BM25 and cosine score scales. */
export function fuseKnowledge(keyword: KnowledgeHit[], semantic: KnowledgeHit[]): KnowledgeHit[] {
  const items = new Map<string, { hit: KnowledgeHit; score: number; order: number }>()
  for (const list of [keyword, semantic]) list.forEach((hit, rank) => {
    const key = `${hit.source_id}:${hit.revision}:${hit.position}`
    const old = items.get(key) ?? { hit, score: 0, order: items.size }
    old.score += 1 / (20 + rank + 1); items.set(key, old)
  })
  return [...items.values()].sort((a, b) => b.score - a.score || a.order - b.order).slice(0, 6).map((r) => r.hit)
}

export async function semanticMatches(env: Env, query: string, trackId: string | null): Promise<KnowledgeHit[]> {
  if (!query.trim() || !env.KNOWLEDGE_VECTORS || !env.AI || !await semanticEnabled(env)) return []
  try { await consumeQuota(env, 'semantic-', 30, 300) }
  catch (e) { if (e instanceof HttpError && e.status === 429) return []; throw e }
  // On timeout/failure the caller keeps lexical results. A dispatched AI call cannot be cancelled.
  const started = Date.now()
  const [values] = await embed(env, [query.slice(0, 500)], 'embedding_query', 3000)
  const result = await bounded(env.KNOWLEDGE_VECTORS.query(values, { namespace: namespace(env), topK: 20, returnMetadata: 'none', returnValues: false,
    ...(trackId ? { filter: { track_key: { $in: [trackId, '_general'] } } } : {}) }), Math.max(1, 4000 - (Date.now() - started)))
  const hits: KnowledgeHit[] = []
  for (const match of result.matches) {
    const parsed = /^(ks_[a-f0-9]{16}):r(\d+):p(\d+)$/.exec(match.id)
    if (!parsed || match.score < 0.3) continue
    // External IDs/metadata are not authoritative. Current D1 version and scope are always checked.
    const row = await env.DB.prepare(`SELECT c.source_id,c.title,c.revision,c.position,c.body,s.url FROM knowledge_chunks c
      JOIN knowledge_sources s ON s.id=c.source_id AND s.revision=c.revision
      WHERE c.source_id=?1 AND c.revision=?2 AND c.position=?3 AND (?4 IS NULL OR s.track_id IS NULL OR s.track_id=?4)
      AND (?5=0 OR EXISTS(SELECT 1 FROM knowledge_safety k WHERE k.source_id=s.id AND k.revision=s.revision AND k.policy=?6))`)
      .bind(parsed[1], Number(parsed[2]), Number(parsed[3]), trackId, Number(env.KNOWLEDGE_CONTENT_POLICY !== 'off'), CONTENT_POLICY_VERSION).first<KnowledgeHit>()
    if (row) hits.push(row)
  }
  return await semanticEnabled(env) ? hits : []
}

interface VectorJob { source_id: string; generation: number; failures: number; indexed_revision: number }
interface Registry { id: string; revision: number; retired_at: number }

export async function processSemanticSource(env: Env, sourceId: string): Promise<number | null> {
  if (!env.KNOWLEDGE_VECTORS) return null
  const now = Date.now(), token = uid('vector'), deadline = now + 45_000
  const job = await env.DB.prepare(`UPDATE knowledge_vector_jobs SET state='indexing',lease_token=?2,lease_until=?3,updated_at=?4
    WHERE source_id=?1 AND next_attempt_at<=?4 AND (state='queued' OR (state='indexing' AND lease_until<?4)) RETURNING *`).bind(sourceId, token, now + 120_000, now).first<VectorJob>()
  if (!job) {
    const pending = await env.DB.prepare('SELECT state,next_attempt_at,lease_until FROM knowledge_vector_jobs WHERE source_id=?1').bind(sourceId).first<{ state: string; next_attempt_at: number; lease_until: number }>()
    if (pending?.state === 'queued') return Math.max(1, Math.ceil((pending.next_attempt_at - now) / 1000))
    if (pending?.state === 'indexing') return Math.max(1, Math.ceil((pending.lease_until - now) / 1000))
    return null
  }
  try {
    const enabled = await semanticEnabled(env)
    const source = enabled ? await env.DB.prepare(`SELECT revision,track_id FROM knowledge_sources s WHERE id=?1 AND (?2=0 OR EXISTS(SELECT 1 FROM knowledge_safety k WHERE k.source_id=s.id AND k.revision=s.revision AND k.policy=?3))`).bind(sourceId, Number(env.KNOWLEDGE_CONTENT_POLICY !== 'off'), CONTENT_POLICY_VERSION).first<{ revision: number; track_id: string | null }>() : null
    const revision = source?.revision ?? 0
    const chunks = source ? (await env.DB.prepare('SELECT title,body,position FROM knowledge_chunks WHERE source_id=?1 AND revision=?2 ORDER BY position').bind(sourceId, revision).all<{ title: string; body: string; position: number }>()).results : []
    const registered = (await env.DB.prepare('SELECT id,revision,retired_at FROM knowledge_vector_ids WHERE source_id=?1').bind(sourceId).all<Registry>()).results
    if (source && chunks.length && (job.indexed_revision !== revision || registered.filter((r) => r.revision === revision && !r.retired_at).length !== chunks.length)) {
      const vectors: VectorizeVector[] = []
      for (let i = 0; i < chunks.length; i += 8) {
        // Re-check consent before every cloud batch.
        if (!await semanticEnabled(env)) throw Error('Semantic disabled')
        const batch = chunks.slice(i, i + 8)
        const values = await embed(env, batch.map((c) => `${c.title}\n${c.body}`), 'embedding_index', Math.max(1, deadline - Date.now()))
        batch.forEach((c, j) => vectors.push({ id: `${sourceId}:r${revision}:p${c.position}`, values: values[j], namespace: namespace(env), metadata: { track_key: source.track_id ?? '_general', source_key: `${sourceId}:r${revision}` } }))
      }
      const still = await env.DB.prepare('SELECT revision FROM knowledge_sources WHERE id=?1').bind(sourceId).first<{ revision: number }>()
      if (still?.revision === revision && await semanticEnabled(env)) {
        // Record IDs before external writes so deletion/recovery knows what may exist remotely.
        await env.DB.batch(vectors.map((v) => env.DB.prepare('INSERT INTO knowledge_vector_ids(id,source_id,revision,position) VALUES (?1,?2,?3,?4) ON CONFLICT(id) DO UPDATE SET retired_at=0').bind(v.id, sourceId, revision, Number(v.id.split(':p')[1]))))
        await bounded(env.KNOWLEDGE_VECTORS.upsert(vectors), Math.max(1, deadline - Date.now()))
        await env.DB.prepare(`UPDATE knowledge_vector_jobs SET indexed_revision=?3,probe_vector=?4 WHERE source_id=?1 AND lease_token=?2 AND generation=?5
          AND EXISTS(SELECT 1 FROM knowledge_sources WHERE id=?1 AND revision=?3)
          AND EXISTS(SELECT 1 FROM settings WHERE key='knowledge_semantic_enabled' AND value='true')`).bind(sourceId, token, revision, encodeProbe(Array.from(vectors[0].values)), job.generation).run()
      }
    }
    const live = await env.DB.prepare('SELECT revision FROM knowledge_sources WHERE id=?1').bind(sourceId).first<{ revision: number }>()
    const keepRevision = await semanticEnabled(env) ? live?.revision ?? 0 : 0
    let awaitingVisibility = false
    if (keepRevision) {
      const currentIds = (await env.DB.prepare('SELECT id FROM knowledge_vector_ids WHERE source_id=?1 AND revision=?2 AND retired_at=0').bind(sourceId, keepRevision).all<{ id: string }>()).results.map((r) => r.id)
      const probe = await env.DB.prepare('SELECT probe_vector FROM knowledge_vector_jobs WHERE source_id=?1 AND indexed_revision=?2').bind(sourceId, keepRevision).first<{ probe_vector: string | null }>()
      // Verify the actual ANN query path, not merely acceptance/durability of a mutation.
      const result = probe?.probe_vector ? await bounded(env.KNOWLEDGE_VECTORS.query(decodeProbe(probe.probe_vector), { namespace: namespace(env), topK: Math.max(1, chunks.length), returnMetadata: 'none', returnValues: false, filter: { source_key: `${sourceId}:r${keepRevision}` } }), 8000) : { matches: [] }
      const visible = new Set(result.matches.map((r) => r.id))
      awaitingVisibility = keepRevision !== revision || !chunks.length || currentIds.length !== chunks.length || currentIds.some((id) => !visible.has(id))
      if (!awaitingVisibility) await env.DB.prepare(`UPDATE knowledge_vector_jobs SET visible_revision=?3 WHERE source_id=?1 AND lease_token=?2 AND generation=?4
        AND EXISTS(SELECT 1 FROM knowledge_sources WHERE id=?1 AND revision=?3)
        AND EXISTS(SELECT 1 FROM settings WHERE key='knowledge_semantic_enabled' AND value='true')`).bind(sourceId, token, keepRevision, job.generation).run()
    }
    if (!keepRevision) await env.DB.prepare('UPDATE knowledge_vector_jobs SET probe_vector=NULL,indexed_revision=0,visible_revision=0 WHERE source_id=?1 AND lease_token=?2').bind(sourceId, token).run()
    await env.DB.prepare('UPDATE knowledge_vector_ids SET retired_at=?3 WHERE source_id=?1 AND revision!=?2 AND retired_at=0').bind(sourceId, keepRevision, Date.now()).run()
    const retired = (await env.DB.prepare('SELECT id,revision,retired_at FROM knowledge_vector_ids WHERE source_id=?1 AND retired_at>0 LIMIT 50').bind(sourceId).all<Registry>()).results
    if (retired.length) {
      const ids = retired.map((r) => r.id)
      await bounded(env.KNOWLEDGE_VECTORS.deleteByIds(ids), 8000)
      const remaining = new Set((await bounded(env.KNOWLEDGE_VECTORS.getByIds(ids), 8000)).map((v) => v.id))
      // Retain the journal for two minutes, covering late/eventually visible vector mutations.
      const confirmed = retired.filter((r) => !remaining.has(r.id) && Date.now() - r.retired_at >= 120_000)
      if (confirmed.length) await env.DB.batch(confirmed.map((r) => env.DB.prepare('DELETE FROM knowledge_vector_ids WHERE id=?1 AND retired_at>0').bind(r.id)))
    }
    const left = (await env.DB.prepare('SELECT count(*) AS n FROM knowledge_vector_ids WHERE source_id=?1 AND retired_at>0').bind(sourceId).first<{ n: number }>())?.n ?? 0
    const pendingCount = left + Number(awaitingVisibility)
    const retryDelay = awaitingVisibility && !left ? 10 : 30
    await env.DB.prepare(`UPDATE knowledge_vector_jobs SET state=CASE WHEN generation!=?3 OR ?4>0 THEN 'queued' ELSE 'ready' END,
      lease_token=NULL,lease_until=0,failures=0,next_attempt_at=CASE WHEN ?4>0 THEN ?5 ELSE 0 END,updated_at=?6 WHERE source_id=?1 AND lease_token=?2`).bind(sourceId, token, job.generation, pendingCount, Date.now() + retryDelay * 1000, Date.now()).run()
    const pending = await env.DB.prepare("SELECT source_id FROM knowledge_vector_jobs WHERE source_id=?1 AND state='queued'").bind(sourceId).first()
    if (!pending) await env.DB.prepare(`DELETE FROM knowledge_vector_jobs WHERE source_id=?1
      AND NOT EXISTS(SELECT 1 FROM knowledge_sources WHERE id=?1) AND NOT EXISTS(SELECT 1 FROM knowledge_vector_ids WHERE source_id=?1)`).bind(sourceId).run()
    return pending ? retryDelay : null
  } catch (e) {
    if (isD1QuotaError(e)) throw e
    const failures = job.failures + 1
    await env.DB.prepare("UPDATE knowledge_vector_jobs SET state=CASE WHEN generation!=?7 THEN 'queued' ELSE ?3 END,failures=CASE WHEN generation!=?7 THEN 0 ELSE ?4 END,lease_token=NULL,lease_until=0,next_attempt_at=?5,updated_at=?6 WHERE source_id=?1 AND lease_token=?2").bind(sourceId, token, failures >= 3 ? 'failed' : 'queued', failures, Date.now() + 30_000, Date.now(), job.generation).run()
    return failures >= 3 ? null : 30
  }
}

export async function recoverSemantic(env: Env, limit = 10) {
  if (!env.KNOWLEDGE_QUEUE || !env.KNOWLEDGE_VECTORS) return
  const now = Date.now()
  const jobs = (await env.DB.prepare(`SELECT j.source_id FROM knowledge_vector_jobs j LEFT JOIN knowledge_sources s ON s.id=j.source_id
    WHERE (j.state='queued' AND j.next_attempt_at<=?1) OR (j.state='indexing' AND j.lease_until<?1)
    ORDER BY (s.id IS NOT NULL) DESC,j.updated_at LIMIT ?2`).bind(now, limit).all<{ source_id: string }>()).results
  for (let i = 0; i < jobs.length; i += 100) {
    const batch = jobs.slice(i, i + 100)
    try {
      if (typeof env.KNOWLEDGE_QUEUE.sendBatch === 'function') await env.KNOWLEDGE_QUEUE.sendBatch(batch.map((job) => ({ body: { vector_source_id: job.source_id } })))
      else for (const job of batch) await env.KNOWLEDGE_QUEUE.send({ vector_source_id: job.source_id })
    } catch { /* The durable rows are retried by the next cron. */ }
  }
}
