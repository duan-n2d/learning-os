import { backgroundPaused, isD1QuotaError, noteD1Quota, quotaRetrySeconds } from './storage-pressure'
import { Hono } from 'hono'
import { bodyLimit } from 'hono/body-limit'
import type { KnowledgeImportJob } from '../shared/knowledge'
import { fetchKnowledge, importHosts, imageHosts, importUrl, ImportFailure } from './knowledge-fetch'
import { knowledgeHash, saveKnowledge } from './knowledge'
import { type Env, HttpError, consumeQuota, uid } from './util'
import { processSemanticSource } from './semantic'
import { assertContentReviewed, assertSourceReviewed } from './content-policy'

export const knowledgeImportApi = new Hono<{ Bindings: Env }>()
knowledgeImportApi.use('/knowledge/imports/*', bodyLimit({ maxSize: 300_000 }))
knowledgeImportApi.use('/knowledge/imports', bodyLimit({ maxSize: 10_000 }))
const JOB_COLUMNS = 'id,url,final_url,track_id,status,title,body,error,attempts,source_id,created_at,updated_at'
async function json(req: { json(): Promise<unknown> }): Promise<Record<string, unknown>> {
  let b: unknown
  try { b = await req.json() } catch { throw new HttpError(400, 'JSON không hợp lệ.') }
  if (!b || typeof b !== 'object' || Array.isArray(b)) throw new HttpError(400, 'Dữ liệu nhập không hợp lệ.')
  return b as Record<string, unknown>
}
async function job(env: Env, id: string) {
  const row = await env.DB.prepare(`SELECT ${JOB_COLUMNS} FROM knowledge_import_jobs WHERE id=?1`).bind(id).first<KnowledgeImportJob>()
  if (!row) throw new HttpError(404, 'Không tìm thấy lượt nhập.')
  return row
}
async function consumeImportBudget(env: Env) {
  await consumeQuota(env, 'import-', 6, 30)
}
async function enqueue(env: Env, id: string) {
  if (!env.KNOWLEDGE_QUEUE) throw new HttpError(503, 'Chưa cấu hình hàng đợi nhập kiến thức.')
  try { await env.KNOWLEDGE_QUEUE.send({ job_id: id }) }
  catch {
    await env.DB.prepare("UPDATE knowledge_import_jobs SET status='failed',error=?2,updated_at=?3 WHERE id=?1 AND status='queued'").bind(id, 'Chưa gửi được vào hàng đợi. Bạn có thể bấm thử lại.', Date.now()).run()
    throw new HttpError(503, 'Chưa gửi được vào hàng đợi. Lượt nhập đã được giữ lại để thử lại.')
  }
}

knowledgeImportApi.get('/knowledge/imports/config', (c) => c.json({ enabled: !!c.env.KNOWLEDGE_QUEUE, hosts: importHosts(c.env), image_hosts: imageHosts(c.env) }))
knowledgeImportApi.post('/knowledge/imports', async (c) => {
  if (!c.env.KNOWLEDGE_QUEUE) throw new HttpError(503, 'Chưa cấu hình hàng đợi nhập kiến thức.')
  const b = await json(c.req)
  if (typeof b.url !== 'string') throw new HttpError(400, 'Cần URL của tài liệu.')
  const url = importUrl(b.url, c.env).href
  if (b.track_id != null && typeof b.track_id !== 'string') throw new HttpError(400, 'Track không hợp lệ.')
  const track = typeof b.track_id === 'string' && b.track_id.trim() ? b.track_id.trim() : null
  if (track && !await c.env.DB.prepare('SELECT id FROM tracks WHERE id=?1').bind(track).first()) throw new HttpError(400, 'Track không tồn tại.')
  const active = await c.env.DB.prepare("SELECT id FROM knowledge_import_jobs WHERE url=?1 AND status IN ('queued','fetching','review')").bind(url).first<{ id: string }>()
  if (active) return c.json(await job(c.env, active.id), 202)
  const pending = await c.env.DB.prepare("SELECT count(*) AS n FROM knowledge_import_jobs WHERE status!='saved'").first<{ n: number }>()
  if ((pending?.n ?? 0) >= 200) throw new HttpError(413, 'Đã có 200 lượt nhập chưa hoàn tất. Xóa lượt cũ không cần thiết trước khi nhập thêm.')
  await consumeImportBudget(c.env)
  const id = uid('ki'), now = Date.now()
  try { await c.env.DB.prepare("INSERT INTO knowledge_import_jobs(id,url,track_id,status,created_at,updated_at) VALUES (?1,?2,?3,'queued',?4,?4)").bind(id, url, track, now).run() }
  catch (e) {
    const same = await c.env.DB.prepare("SELECT id FROM knowledge_import_jobs WHERE url=?1 AND status IN ('queued','fetching','review')").bind(url).first<{ id: string }>()
    if (same) return c.json(await job(c.env, same.id), 202)
    throw e
  }
  await enqueue(c.env, id)
  return c.json(await job(c.env, id), 202)
})
knowledgeImportApi.get('/knowledge/imports', async (c) => c.json((await c.env.DB.prepare(`SELECT ${JOB_COLUMNS.replace('body,', '')} FROM knowledge_import_jobs ORDER BY created_at DESC,id DESC LIMIT 30`).all()).results))
knowledgeImportApi.get('/knowledge/imports/:id', async (c) => c.json(await job(c.env, c.req.param('id'))))
knowledgeImportApi.post('/knowledge/imports/:id/retry', async (c) => {
  if (!c.env.KNOWLEDGE_QUEUE) throw new HttpError(503, 'Chưa cấu hình hàng đợi.')
  const row = await job(c.env, c.req.param('id'))
  importUrl(row.url, c.env)
  await consumeImportBudget(c.env)
  const now = Date.now()
  const out = await c.env.DB.prepare(`UPDATE knowledge_import_jobs SET status='queued',error=NULL,attempts=0,lease_token=NULL,lease_until=0,updated_at=?2
    WHERE id=?1 AND (status='failed' OR (status='queued' AND updated_at<?3) OR (status='fetching' AND lease_until<?2)) RETURNING id`).bind(row.id, now, now - 120_000).first()
  if (!out) throw new HttpError(409, 'Lượt nhập đang chạy hoặc đã xử lý. Tải lại trạng thái.')
  await enqueue(c.env, row.id)
  return c.json(await job(c.env, row.id), 202)
})
knowledgeImportApi.post('/knowledge/imports/:id/approve', async (c) => {
  const row = await job(c.env, c.req.param('id'))
  if (row.status === 'saved') return c.json(row)
  if (row.status !== 'review') throw new HttpError(409, 'Chỉ lưu được bản nháp đã trích xong.')
  const b = await json(c.req)
  const title = b.title ?? row.title, body = b.body ?? row.body
  if (typeof title !== 'string' || !title.trim() || title.length > 200 || typeof body !== 'string' || !body.trim() || body.length > 60_000) throw new HttpError(400, 'Cần tiêu đề 1–200 ký tự và nội dung 1–60.000 ký tự.')
  const normalized = body.replace(/\r\n?/g, '\n').trim()
  await assertContentReviewed(c.env, title, normalized, row.final_url ?? row.url, b.moderation_receipt)
  const hash = await knowledgeHash(normalized)
  const existing = await c.env.DB.prepare('SELECT id,revision FROM knowledge_sources WHERE content_hash=?1').bind(hash).first<{ id: string; revision: number }>()
  if (existing) {
    await assertSourceReviewed(c.env, existing.id, existing.revision)
    await c.env.DB.prepare("UPDATE knowledge_import_jobs SET status='saved',source_id=?2,body='',error=NULL,updated_at=?3 WHERE id=?1 AND status='review'").bind(row.id, existing.id, Date.now()).run()
  } else {
    try { await saveKnowledge(c.env, { json: async () => ({ title, body: normalized, url: row.final_url ?? row.url, track_id: row.track_id, moderation_receipt: b.moderation_receipt }) }, undefined, row.id) }
    catch (e) {
      // A concurrent approval is idempotent; unrelated validation/conflicts remain visible.
      let current = await job(c.env, row.id)
      if (current.status === 'review' && e instanceof HttpError && e.status === 409) {
        const duplicate = await c.env.DB.prepare('SELECT id FROM knowledge_sources WHERE content_hash=?1').bind(hash).first<{ id: string }>()
        if (duplicate) {
          await c.env.DB.prepare("UPDATE knowledge_import_jobs SET status='saved',source_id=?2,body='',error=NULL,updated_at=?3 WHERE id=?1 AND status='review'").bind(row.id, duplicate.id, Date.now()).run()
          current = await job(c.env, row.id)
        }
      }
      if (current.status !== 'saved') throw e
    }
  }
  return c.json(await job(c.env, row.id))
})
knowledgeImportApi.delete('/knowledge/imports/:id', async (c) => {
  await c.env.DB.prepare('DELETE FROM knowledge_import_jobs WHERE id=?1').bind(c.req.param('id')).run()
  return c.json({ deleted: true })
})

/** Lease + status compare makes duplicate Queue delivery safe; staged text is not searchable. */
export async function processKnowledgeImport(env: Env, id: string): Promise<number | null> {
  const now = Date.now(), token = uid('lease')
  const row = await env.DB.prepare(`UPDATE knowledge_import_jobs SET status='fetching',attempts=attempts+1,lease_token=?2,lease_until=?3,updated_at=?4
    WHERE id=?1 AND attempts<3 AND (status='queued' OR (status='fetching' AND lease_until<?4)) RETURNING *`).bind(id, token, now + 90_000, now).first<KnowledgeImportJob>()
  if (!row) {
    const current = await env.DB.prepare('SELECT status,lease_until,attempts FROM knowledge_import_jobs WHERE id=?1').bind(id).first<{ status: string; lease_until: number; attempts: number }>()
    if (current?.status === 'fetching' && current.lease_until > now) return Math.max(1, Math.ceil((current.lease_until - now) / 1000))
    if (current && ['queued', 'fetching'].includes(current.status) && current.attempts >= 3) await env.DB.prepare("UPDATE knowledge_import_jobs SET status='failed',error=?2,updated_at=?3 WHERE id=?1 AND lease_until<=?3").bind(id, 'Đã hết 3 lần thử. Bạn có thể thử lại thủ công.', now).run()
    return null
  }
  try {
    const doc = await fetchKnowledge(row.url, env)
    await env.DB.prepare("UPDATE knowledge_import_jobs SET status='review',title=?3,body=?4,final_url=?5,error=NULL,lease_until=0,lease_token=NULL,updated_at=?6 WHERE id=?1 AND lease_token=?2 AND status='fetching'").bind(id, token, doc.title, doc.body, doc.url, Date.now()).run()
    return null
  } catch (e) {
    if (isD1QuotaError(e)) throw e
    const retry = e instanceof ImportFailure && e.transient && row.attempts < 3
    const error = e instanceof ImportFailure || e instanceof HttpError ? e.message : 'Không trích được tài liệu. Hãy thử nhập văn bản.'
    await env.DB.prepare('UPDATE knowledge_import_jobs SET status=?3,error=?4,lease_until=0,lease_token=NULL,updated_at=?5 WHERE id=?1 AND lease_token=?2 AND status=\'fetching\'').bind(id, token, retry ? 'queued' : 'failed', error, Date.now()).run()
    return retry ? 30 : null
  }
}

export async function consumeKnowledgeQueue(batch: MessageBatch<unknown>, env: Env) {
  for (const message of batch.messages) {
    if (backgroundPaused(env)) { message.retry({ delaySeconds: quotaRetrySeconds() }); continue }
    const body = message.body as { job_id?: unknown; vector_source_id?: unknown } | null
    if (body && typeof body.vector_source_id === 'string' && /^ks_[a-f0-9]{16}$/.test(body.vector_source_id)) {
      try {
        const delay = await processSemanticSource(env, body.vector_source_id)
        if (delay === null) message.ack()
        else message.retry({ delaySeconds: delay })
      } catch (e) {
        if (isD1QuotaError(e)) noteD1Quota(env)
        message.retry({ delaySeconds: isD1QuotaError(e) ? quotaRetrySeconds() : 30 })
      }
      continue
    }
    if (!body || typeof body.job_id !== 'string' || !/^ki_[a-f0-9]{16}$/.test(body.job_id)) { message.ack(); continue }
    try {
      const delay = await processKnowledgeImport(env, body.job_id)
      if (delay === null) message.ack()
      else message.retry({ delaySeconds: delay })
    } catch (e) {
        if (isD1QuotaError(e)) noteD1Quota(env)
        message.retry({ delaySeconds: isD1QuotaError(e) ? quotaRetrySeconds() : 30 })
      }
  }
}

/** Repair enqueue/worker crashes without requiring the browser to remain open. */
export async function recoverKnowledgeImports(env: Env) {
  if (!env.KNOWLEDGE_QUEUE) return
  const now = Date.now()
  const rows = (await env.DB.prepare("SELECT id FROM knowledge_import_jobs WHERE (status='queued' AND updated_at<?1) OR (status='fetching' AND lease_until<?2) ORDER BY updated_at LIMIT 10").bind(now - 120_000, now).all<{ id: string }>()).results
  for (const row of rows) await env.KNOWLEDGE_QUEUE.send({ job_id: row.id })
}
