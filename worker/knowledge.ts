import { Hono } from 'hono'
import { bodyLimit } from 'hono/body-limit'
import type { KnowledgeDocument, KnowledgeHit, KnowledgeSource } from '../shared/knowledge'
import { type Env, HttpError, consumeQuota, uid } from './util'
import { assertContentReviewed, POLICY, approveExistingSource } from './content-policy'
import { publicHttpsUrl } from '../shared/public-url'
import { assertHostNotBlocked } from './knowledge-fetch'
import { fuseKnowledge, nudgeSemantic, semanticMatches, vectorChangeStatement } from './semantic'

export const knowledgeApi = new Hono<{ Bindings: Env }>()
knowledgeApi.use('/knowledge/*', bodyLimit({ maxSize: 300_000 }))

/** No overlap: every character belongs to exactly one source position. */
export function splitKnowledge(body: string): string[] {
  const chunks: string[] = []
  for (let start = 0; start < body.length;) {
    let end = Math.min(start + 1800, body.length)
    if (end < body.length) {
      const boundary = body.lastIndexOf('\n', end)
      if (boundary > start + 900) end = boundary + 1
      // Never split a UTF-16 surrogate pair.
      if (/[\uD800-\uDBFF]/.test(body[end - 1])) end--
    }
    chunks.push(body.slice(start, end))
    start = end
  }
  return chunks
}

export function searchExpression(query: string): string {
  const terms = [...new Set(query.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? [])].slice(0, 12)
  return terms.map((term) => `"${term}"`).join(' OR ')
}

export async function searchKnowledge(env: Env, query: string, trackId: string | null = null, options: { semantic?: boolean } = {}): Promise<KnowledgeHit[]> {
  const expression = searchExpression(query)
  if (!expression) return []
  const rows = await env.DB.prepare(`SELECT c.source_id, c.title, c.revision, c.position, c.body, s.url
    FROM knowledge_fts JOIN knowledge_chunks c ON c.id = knowledge_fts.rowid
    JOIN knowledge_sources s ON s.id = c.source_id AND s.revision = c.revision
    WHERE knowledge_fts MATCH ?1 AND (?2 IS NULL OR s.track_id IS NULL OR s.track_id = ?2)
    AND (?3=0 OR EXISTS(SELECT 1 FROM knowledge_safety k WHERE k.source_id=s.id AND k.revision=s.revision AND k.policy=?4))
    ORDER BY bm25(knowledge_fts, 4.0, 1.0), c.source_id, c.position LIMIT 6`).bind(expression, trackId, Number(env.KNOWLEDGE_CONTENT_POLICY !== 'off'), POLICY).all<KnowledgeHit>()
  if (options.semantic === false) return rows.results
  try { return fuseKnowledge(rows.results, await semanticMatches(env, query, trackId)) }
  catch { return rows.results }
}

export async function readKnowledge(env: Env, id: string): Promise<KnowledgeDocument> {
  const row = await env.DB.prepare(`SELECT s.*, r.body FROM knowledge_sources s JOIN knowledge_revisions r
    ON r.source_id = s.id AND r.revision = s.revision WHERE s.id = ?1`).bind(id).first<KnowledgeDocument>()
  if (!row) throw new HttpError(404, 'Không tìm thấy nguồn kiến thức.')
  return row
}

async function input(req: { json(): Promise<unknown> }) {
  let raw: unknown
  try { raw = await req.json() } catch { throw new HttpError(400, 'Dữ liệu JSON không hợp lệ.') }
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) throw new HttpError(400, 'Cần một tài liệu.')
  const b = raw as Record<string, unknown>
  if (typeof b.title !== 'string' || !b.title.trim() || b.title.length > 200) throw new HttpError(400, 'Tiêu đề cần 1–200 ký tự.')
  if (typeof b.body !== 'string' || !b.body.trim() || b.body.length > 60_000) throw new HttpError(400, 'Nội dung cần 1–60.000 ký tự.')
  let url: string | null = null
  if (b.url != null && b.url !== '') {
    if (typeof b.url !== 'string' || b.url.length > 2000) throw new HttpError(400, 'URL nguồn không hợp lệ.')
    try { url = publicHttpsUrl(b.url).href }
    catch { throw new HttpError(400, 'URL nguồn phải là HTTPS công khai, không chứa tài khoản hoặc IP riêng.') }
  }
  if (b.track_id != null && b.track_id !== '' && typeof b.track_id !== 'string') throw new HttpError(400, 'Track không hợp lệ.')
  return { title: b.title.trim(), body: b.body.replace(/\r\n?/g, '\n').trim(), url,
    track_id: typeof b.track_id === 'string' && b.track_id.trim() ? b.track_id.trim() : null,
    base_revision: b.base_revision, moderation_receipt: b.moderation_receipt }
}

export async function knowledgeHash(body: string) {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(body))
  return Array.from(new Uint8Array(digest), (x) => x.toString(16).padStart(2, '0')).join('')
}

export async function saveKnowledge(env: Env, req: { json(): Promise<unknown> }, id?: string, importJobId?: string) {
  const b = await input(req)
  if (b.url) assertHostNotBlocked(new URL(b.url), env)
  if (b.track_id && !await env.DB.prepare('SELECT id FROM tracks WHERE id = ?1').bind(b.track_id).first()) throw new HttpError(400, 'Track không tồn tại.')
  const old = id ? await readKnowledge(env, id) : null
  if (old && b.base_revision !== old.revision) throw new HttpError(409, 'Nguồn đã thay đổi. Mở lại bản mới trước khi lưu.')
  const hash = await knowledgeHash(b.body)
  const duplicate = await env.DB.prepare('SELECT id FROM knowledge_sources WHERE content_hash = ?1 AND id != ?2').bind(hash, id ?? '').first<{ id: string }>()
  if (duplicate) throw new HttpError(409, `Nội dung này đã có: ${duplicate.id}. Mở nguồn đó để bổ sung.`)
  if (old && old.body === b.body && old.title === b.title && old.url === b.url && old.track_id === b.track_id) { await approveExistingSource(env, old, b.moderation_receipt); return old }
  const safety = await assertContentReviewed(env, b.title, b.body, b.url, b.moderation_receipt)
  const capacity = await env.DB.prepare(`SELECT (SELECT count(*) FROM knowledge_sources) AS sources,(SELECT coalesce(sum(length(body)),0) FROM knowledge_revisions) AS history`).first<{ sources: number; history: number }>()
  if ((!old && (capacity?.sources ?? 0) >= 500) || (capacity?.history ?? 0) + b.body.length > 24000000 || (old?.revision ?? 0) >= 50) throw new HttpError(413, 'Kho đạt giới hạn 500 nguồn, 50 phiên bản/nguồn hoặc 24 triệu ký tự lịch sử. Xuất backup và quản lý nguồn trước khi thêm.')
  if (env.KNOWLEDGE_WRITE_LIMITS !== 'off') await consumeQuota(env, 'knowledge-', 6, 60)
  const sourceId = id ?? (importJobId ? `ks_${importJobId.slice(3)}` : uid('ks'))
  const revision = (old?.revision ?? 0) + 1
  const now = Date.now()
  const statements = [old
    ? env.DB.prepare('UPDATE knowledge_sources SET title=?2, url=?3, track_id=?4, revision=?5, content_hash=?6, updated_at=?7 WHERE id=?1 AND revision=?8').bind(sourceId, b.title, b.url, b.track_id, revision, hash, now, old.revision)
    : importJobId
      ? env.DB.prepare(`INSERT INTO knowledge_sources (id,title,url,track_id,revision,content_hash,created_at,updated_at)
        SELECT ?1,?2,?3,?4,?5,?6,?7,?7 WHERE EXISTS(SELECT 1 FROM knowledge_import_jobs WHERE id=?8 AND status='review')`).bind(sourceId, b.title, b.url, b.track_id, revision, hash, now, importJobId)
      : env.DB.prepare('INSERT INTO knowledge_sources (id,title,url,track_id,revision,content_hash,created_at,updated_at) VALUES (?1,?2,?3,?4,?5,?6,?7,?7)').bind(sourceId, b.title, b.url, b.track_id, revision, hash, now),
    env.DB.prepare('INSERT INTO knowledge_revisions (source_id,revision,title,url,track_id,body,content_hash,created_at) VALUES (?1,?2,?3,?4,?5,?6,?7,?8)').bind(sourceId, revision, b.title, b.url, b.track_id, b.body, hash, now),
    env.DB.prepare('DELETE FROM knowledge_chunks WHERE source_id=?1').bind(sourceId),
    ...splitKnowledge(b.body).map((chunk, position) => env.DB.prepare('INSERT INTO knowledge_chunks (source_id,revision,position,title,body) VALUES (?1,?2,?3,?4,?5)').bind(sourceId, revision, position, b.title, chunk)),
  ]
  if (safety) statements.push(env.DB.prepare('INSERT INTO knowledge_safety(source_id,revision,policy,provider,mode,assessed_at) VALUES(?1,?2,?3,?4,?5,?6)').bind(sourceId, revision, safety.policy, safety.provider, safety.mode, safety.assessed_at))
  if (importJobId) statements.push(env.DB.prepare("UPDATE knowledge_import_jobs SET status='saved',source_id=?2,body='',error=NULL,updated_at=?3 WHERE id=?1 AND status='review'").bind(importJobId, sourceId, now))
  statements.push(vectorChangeStatement(env, sourceId))
  try { await env.DB.batch(statements) }
  catch (e) {
    if (/UNIQUE|constraint/i.test(String(e))) throw new HttpError(409, 'Nguồn bị trùng hoặc vừa được cập nhật. Tải lại trước khi lưu.')
    throw e
  }
  await nudgeSemantic(env, sourceId)
  return readKnowledge(env, sourceId)
}

knowledgeApi.get('/knowledge', async (c) => {
  // Stable cursor avoids skipping rows with identical timestamps.
  const cursor = c.req.query('before') ?? ''
  const parts = cursor ? /^(\d+)\.(ks_[a-f0-9]{16})$/.exec(cursor) : null
  if (cursor && (!parts || !Number.isSafeInteger(Number(parts[1])))) throw new HttpError(400, 'Trang nguồn không hợp lệ.')
  const rows = await c.env.DB.prepare(`SELECT id,title,url,track_id,revision,created_at,updated_at,
    CASE WHEN ?3=0 THEN 1 ELSE EXISTS(SELECT 1 FROM knowledge_safety k WHERE k.source_id=knowledge_sources.id AND k.revision=knowledge_sources.revision AND k.policy=?4) END AS reviewed FROM knowledge_sources
    WHERE (?1 = 0 OR created_at < ?1 OR (created_at = ?1 AND id < ?2)) ORDER BY created_at DESC,id DESC LIMIT 31`).bind(parts ? Number(parts[1]) : 0, parts?.[2] ?? '', Number(c.env.KNOWLEDGE_CONTENT_POLICY !== 'off'), POLICY).all<KnowledgeSource>()
  const last = rows.results[29]
  return c.json({ items: rows.results.slice(0, 30).map((s) => ({ ...s, reviewed: !!s.reviewed })), next: rows.results.length > 30 ? `${last.created_at}.${last.id}` : null })
})
knowledgeApi.get('/knowledge/search', async (c) => c.json(await searchKnowledge(c.env, (c.req.query('q') ?? '').slice(0, 500), c.req.query('track_id') || null, { semantic: c.req.query('mode') !== 'keyword' })))
knowledgeApi.post('/knowledge/sources', async (c) => c.json(await saveKnowledge(c.env, c.req), 201))
knowledgeApi.get('/knowledge/sources/:id', async (c) => c.json(await readKnowledge(c.env, c.req.param('id'))))
knowledgeApi.put('/knowledge/sources/:id', async (c) => c.json(await saveKnowledge(c.env, c.req, c.req.param('id'))))
knowledgeApi.get('/knowledge/sources/:id/revisions', async (c) => {
  await readKnowledge(c.env, c.req.param('id'))
  return c.json((await c.env.DB.prepare('SELECT revision,title,created_at FROM knowledge_revisions WHERE source_id=?1 ORDER BY revision DESC LIMIT 100').bind(c.req.param('id')).all()).results)
})
knowledgeApi.get('/knowledge/sources/:id/revisions/:revision', async (c) => {
  const row = await c.env.DB.prepare('SELECT * FROM knowledge_revisions WHERE source_id=?1 AND revision=?2').bind(c.req.param('id'), Number(c.req.param('revision'))).first()
  if (!row) throw new HttpError(404, 'Không tìm thấy phiên bản.')
  return c.json(row)
})
knowledgeApi.delete('/knowledge/sources/:id', async (c) => {
  await readKnowledge(c.env, c.req.param('id'))
  await c.env.DB.batch([vectorChangeStatement(c.env, c.req.param('id')),
    c.env.DB.prepare('UPDATE knowledge_vector_jobs SET probe_vector=NULL,indexed_revision=0,visible_revision=0 WHERE source_id=?1').bind(c.req.param('id')),
    c.env.DB.prepare('DELETE FROM knowledge_sources WHERE id=?1').bind(c.req.param('id'))])
  await nudgeSemantic(c.env, c.req.param('id'))
  return c.json({ deleted: true })
})
