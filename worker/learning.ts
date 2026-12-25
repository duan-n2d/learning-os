import { activeCardIdentityPredicate } from './card-identity'
import { Hono } from 'hono'
import type { LearningHit, ReviewRecommendation } from '../shared/learning'
import { type Env, HttpError } from './util'
import { CONTENT_POLICY_VERSION } from '../shared/content-safety'

export const learningApi = new Hono<{ Bindings: Env }>()
export const normalizeConcept = (s: string) => s.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim()
export async function conceptCatalog(env: Env) {
  const rows = (await env.DB.prepare('SELECT id,title,summary,aliases FROM concepts ORDER BY id').all<{ id: string; title: string; summary: string; aliases: string }>()).results
  return rows.map((r) => ({ ...r, aliases: JSON.parse(r.aliases) as string[] }))
}

const CURRICULUM_DOCUMENTS = `
 SELECT 'article' AS type,id,title,body,track_id,NULL AS revision FROM articles
 UNION ALL SELECT 'learn',id,title,summary || char(10) || coalesce((SELECT group_concat(json_extract(value,'$.body'),char(10)) FROM json_each(data,'$.steps')),''),track_id,NULL FROM learn_lessons
 UNION ALL SELECT 'lesson',id,title,guide,track_id,NULL FROM lessons
 UNION ALL SELECT 'deck',id,name,description,track_id,NULL FROM decks
 UNION ALL SELECT 'question',id,stem,explanation,track_id,NULL FROM questions WHERE active=1`
const DOCUMENTS = `SELECT * FROM curriculum
 UNION ALL SELECT 'knowledge',s.id,s.title,r.body,s.track_id,s.revision FROM knowledge_sources s JOIN knowledge_revisions r ON r.source_id=s.id AND r.revision=s.revision WHERE (?5=0 OR EXISTS(SELECT 1 FROM knowledge_safety k WHERE k.source_id=s.id AND k.revision=s.revision AND k.policy=?6))`
const MATCHES = `
 SELECT content_type AS type,content_id AS id,concept_id FROM content_concepts
 UNION ALL SELECT 'knowledge',k.source_id,k.concept_id FROM knowledge_concept_links k JOIN knowledge_sources s ON s.id=k.source_id AND s.revision=k.revision WHERE (?5=0 OR EXISTS(SELECT 1 FROM knowledge_safety ks WHERE ks.source_id=s.id AND ks.revision=s.revision AND ks.policy=?6))`

function href(type: string, id: string, track: string | null) {
  if (type === 'knowledge') return `/knowledge/${id}`
  if (type === 'article') return `/library/${id}`
  if (type === 'learn') return `/learn/${id}`
  if (type === 'deck') return `/review?deck=${encodeURIComponent(id)}`
  if (type === 'question') return `/tracks/${encodeURIComponent(track ?? '')}/questions`
  return `/tracks/${encodeURIComponent(track ?? '')}`
}

/** Evidence is bounded, read-only, and always hydrated from current content. */
export async function learningResources(env: Env, concepts: string[], track: string | null = null, query = '', limit = 8): Promise<LearningHit[]> {
  const terms = [...new Set(query.toLowerCase().match(/[\p{L}\p{N}]{3,}/gu) ?? [])].slice(0, 4)
  const ids = JSON.stringify(concepts.slice(0, 16))
  const words = JSON.stringify(terms)
  // D1 allows five SELECT terms per compound; keep the five curriculum types
  // materialized separately before adding personal sources in a second compound.
  const rows = (await env.DB.prepare(`WITH curriculum AS MATERIALIZED (${CURRICULUM_DOCUMENTS}), docs AS MATERIALIZED (${DOCUMENTS}), links AS MATERIALIZED (${MATCHES}), matched AS (
    SELECT d.type,d.id,d.title,d.body,d.track_id,d.revision,
      coalesce((SELECT min(nullif(instr(lower(d.body),value),0)) FROM json_each(?3)),1) AS hit_offset,
      coalesce((SELECT json_group_array(DISTINCT concept_id) FROM links l WHERE l.type=d.type AND l.id=d.id AND l.concept_id IN (SELECT value FROM json_each(?1))),'[]') AS via
    FROM docs d WHERE (?2 IS NULL OR d.track_id IS NULL OR d.track_id=?2) AND (
      EXISTS(SELECT 1 FROM links l WHERE l.type=d.type AND l.id=d.id AND l.concept_id IN (SELECT value FROM json_each(?1)))
      OR EXISTS(SELECT 1 FROM json_each(?3) w WHERE instr(lower(d.title || ' ' || d.body), w.value)>0)))
    SELECT type,id,title,substr(body,max(1,hit_offset-120),1100) AS body,track_id,revision,via FROM (SELECT *,row_number() OVER(PARTITION BY type ORDER BY (via!='[]') DESC,id) AS type_rank FROM matched)
    ORDER BY (via!='[]') DESC,type_rank,CASE type WHEN 'article' THEN 0 WHEN 'learn' THEN 1 WHEN 'knowledge' THEN 2 WHEN 'lesson' THEN 3 WHEN 'deck' THEN 4 ELSE 5 END,id LIMIT ?4`).bind(ids, track, words, Math.min(12, limit), Number(env.KNOWLEDGE_CONTENT_POLICY !== 'off'), CONTENT_POLICY_VERSION).all<{ type: LearningHit['type']; id: string; title: string; body: string; track_id: string | null; via: string; revision: number | null }>()).results
  return rows.map((r) => {
    return { ...r, href: href(r.type, r.id, r.track_id) + (r.type === 'knowledge' ? `?revision=${r.revision}` : ''), via: JSON.parse(r.via) }
  })
}

/** One graph hop only, combining curated edges and current approved personal edges. */
export async function expandConcepts(env: Env, ids: string[], track: string | null = null) {
  if (!ids.length) return []
  const rows = (await env.DB.prepare(`WITH edges AS (
    SELECT from_id,to_id,type FROM concept_edges
    UNION ALL SELECT e.from_id,e.to_id,e.type FROM knowledge_concept_edges e JOIN knowledge_sources s ON s.id=e.source_id AND s.revision=e.revision WHERE (?2 IS NULL OR s.track_id IS NULL OR s.track_id=?2) AND (?3=0 OR EXISTS(SELECT 1 FROM knowledge_safety k WHERE k.source_id=s.id AND k.revision=s.revision AND k.policy=?4)))
    SELECT DISTINCT CASE WHEN from_id IN (SELECT value FROM json_each(?1)) THEN to_id ELSE from_id END AS id FROM edges
    WHERE from_id IN (SELECT value FROM json_each(?1)) OR (type='related' AND to_id IN (SELECT value FROM json_each(?1))) LIMIT 8`).bind(JSON.stringify(ids.slice(0, 8)), track, Number(env.KNOWLEDGE_CONTENT_POLICY !== 'off'), CONTENT_POLICY_VERSION).all<{ id: string }>()).results
  return [...new Set([...ids, ...rows.map((r) => r.id)])].slice(0, 16)
}

export async function sourceConcepts(env: Env, sourceIds: string[], track: string | null = null) {
  if (!sourceIds.length) return []
  return (await env.DB.prepare(`SELECT DISTINCT k.concept_id AS id FROM knowledge_concept_links k JOIN knowledge_sources s ON s.id=k.source_id AND s.revision=k.revision
    WHERE k.source_id IN (SELECT value FROM json_each(?1)) AND (?2 IS NULL OR s.track_id IS NULL OR s.track_id=?2) AND (?3=0 OR EXISTS(SELECT 1 FROM knowledge_safety ks WHERE ks.source_id=s.id AND ks.revision=s.revision AND ks.policy=?4)) LIMIT 8`).bind(JSON.stringify(sourceIds), track, Number(env.KNOWLEDGE_CONTENT_POLICY !== 'off'), CONTENT_POLICY_VERSION).all<{ id: string }>()).results.map((r) => r.id)
}

export async function searchLearning(env: Env, query: string, track: string | null = null, personalIds: string[] = []) {
  const normalized = ` ${normalizeConcept(query)} `
  const catalog = await conceptCatalog(env)
  const matches = catalog.filter((c) => [c.id, c.title, ...c.aliases].some((s) => { const n = normalizeConcept(s); return n.length >= 2 && normalized.includes(` ${n} `) })).map((c) => c.id).slice(0, 8)
  const direct = [...new Set([...matches, ...await sourceConcepts(env, personalIds, track)])].slice(0, 8)
  return learningResources(env, await expandConcepts(env, direct, track), track, query)
}

async function reviewConcepts(env: Env, type: 'card' | 'question', id: string) {
  return (await env.DB.prepare(type === 'card'
    ? `SELECT DISTINCT c.id,c.title FROM cards a JOIN content_concepts cc ON (cc.content_type='deck' AND cc.content_id=a.deck_id) OR (cc.content_type='card' AND cc.content_id=a.id) JOIN concepts c ON c.id=cc.concept_id WHERE a.id=?1 LIMIT 8`
    : `SELECT DISTINCT c.id,c.title FROM content_concepts cc JOIN concepts c ON c.id=cc.concept_id WHERE cc.content_type='question' AND cc.content_id=?1 LIMIT 8`).bind(id).all<{ id: string; title: string }>()).results
}

export async function reviewRecommendations(env: Env, cardId?: string): Promise<ReviewRecommendation[]> {
  const candidates = cardId
    ? (await env.DB.prepare(`SELECT 'card' AS type,c.id,c.front AS title,d.track_id,c.deck_id FROM cards c JOIN decks d ON d.id=c.deck_id WHERE c.id=?1 AND c.suspended=0 AND ${activeCardIdentityPredicate}`).bind(cardId).all<{ type: 'card'; id: string; title: string; track_id: string; deck_id: string }>()).results
    : (await env.DB.prepare(`SELECT 'card' AS type,c.id,c.front AS title,d.track_id,c.deck_id,r.reviewed_at AS time FROM review_log r JOIN cards c ON c.id=r.card_id JOIN decks d ON d.id=c.deck_id
        WHERE r.rating<=2 AND c.suspended=0 AND ${activeCardIdentityPredicate} AND r.reviewed_at=(SELECT max(r2.reviewed_at) FROM review_log r2 WHERE r2.card_id=r.card_id)
        UNION ALL SELECT 'question',q.id,q.stem,q.track_id,NULL,a.answered_at FROM exam_answers a JOIN questions q ON q.id=a.question_id JOIN exams e ON e.id=a.exam_id
        WHERE a.correct=0 AND q.active=1 AND e.submitted_at IS NOT NULL AND a.answered_at=(SELECT max(a2.answered_at) FROM exam_answers a2 JOIN exams e2 ON e2.id=a2.exam_id WHERE a2.question_id=a.question_id AND e2.submitted_at IS NOT NULL)
        ORDER BY time DESC LIMIT 6`).all<{ type: 'card' | 'question'; id: string; title: string; track_id: string; deck_id: string | null }>()).results
  const out: ReviewRecommendation[] = []
  for (const c of [...new Map(candidates.map((x) => [`${x.type}:${x.id}`, x])).values()].slice(0, 4)) {
    const concepts = await reviewConcepts(env, c.type, c.id)
    const resources = await learningResources(env, concepts.map((x) => x.id), c.track_id, '', 8)
    out.push({ type: c.type, id: c.id, title: c.title, reason: cardId ? 'Nguồn liên quan đến thẻ này; liên kết concept có thể ở cấp deck.' : c.type === 'card' ? 'Lần ôn gần nhất được đánh dấu quên/khó; concept có thể ở cấp deck.' : 'Câu trả lời được chấm sai trong bài kiểm tra đã nộp.', href: c.type === 'card' ? `/review?deck=${encodeURIComponent(c.deck_id ?? '')}` : `/tracks/${c.track_id}/questions`, concepts, resources: resources.filter((r) => r.type !== 'question' && r.type !== 'deck') })
  }
  return out
}

learningApi.get('/learning/search', async (c) => c.json(await searchLearning(c.env, (c.req.query('q') ?? '').slice(0, 500), c.req.query('track_id') || null)))
learningApi.get('/learning/recommendations', async (c) => c.json(await reviewRecommendations(c.env)))
learningApi.get('/learning/cards/:id', async (c) => c.json(await reviewRecommendations(c.env, c.req.param('id'))))
learningApi.get('/learning/content', async (c) => {
  const type = c.req.query('type') ?? '', id = (c.req.query('id') ?? '').slice(0, 200)
  const tables: Record<string, string> = { article: 'articles', learn: 'learn_lessons', lesson: 'lessons', deck: 'decks', question: 'questions' }
  const table = Object.hasOwn(tables, type) ? tables[type] : null
  if (!table) throw new HttpError(400, 'Loại nội dung không hợp lệ.')
  const content = await c.env.DB.prepare(`SELECT track_id FROM ${table} WHERE id=?1${type === 'question' ? ' AND active=1' : ''}`).bind(id).first<{ track_id: string }>()
  if (!content) throw new HttpError(404, 'Không tìm thấy nội dung.')
  const concepts = (await c.env.DB.prepare(`SELECT c.id,c.title FROM content_concepts cc JOIN concepts c ON c.id=cc.concept_id WHERE cc.content_type=?1 AND cc.content_id=?2 ORDER BY c.title LIMIT 8`).bind(type, id).all<{ id: string; title: string }>()).results
  const resources = await learningResources(c.env, await expandConcepts(c.env, concepts.map((x) => x.id), content.track_id), content.track_id)
  return c.json({ concepts, resources: resources.filter((r) => r.type !== type || r.id !== id) })
})
learningApi.get('/knowledge/sources/:id/related', async (c) => {
  const source = await c.env.DB.prepare('SELECT track_id FROM knowledge_sources WHERE id=?1').bind(c.req.param('id')).first<{ track_id: string | null }>()
  if (!source) throw new HttpError(404, 'Nguồn không tồn tại.')
  const ids = await sourceConcepts(c.env, [c.req.param('id')], source.track_id)
  return c.json((await learningResources(c.env, await expandConcepts(c.env, ids, source.track_id), source.track_id)).filter((r) => r.id !== c.req.param('id')))
})
