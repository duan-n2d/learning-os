import { Hono } from 'hono'
import type { Concept, ConceptContent, ConceptEdge, ConceptSummary } from '../shared/types'
import { type Env, HttpError, parseJson } from './util'
import { CONTENT_POLICY_VERSION } from '../shared/content-safety'
import { loadConceptEvidence } from './concept-evidence'

export const conceptsApi = new Hono<{ Bindings: Env }>()

const conceptId = (namespace: string, slug: string) => `${namespace}/${slug}`

interface ConceptRow extends Omit<ConceptSummary, 'aliases'> { aliases: string }

const toSummary = (r: ConceptRow): ConceptSummary => ({
  id: r.id,
  title: r.title,
  kind: r.kind,
  summary: r.summary,
  aliases: parseJson<string[]>(r.aliases, []),
})

const CONTENT_SELECT = `
  SELECT cc.content_type, cc.content_id, cc.role,
    coalesce(a.title, ll.title, d.name, l.title, substr(q.stem, 1, 120)) AS title,
    coalesce(a.track_id, ll.track_id, d.track_id, q.track_id, l.track_id) AS track_id,
    t.name AS track_name
  FROM content_concepts cc
  LEFT JOIN articles a ON cc.content_type = 'article' AND a.id = cc.content_id
  LEFT JOIN learn_lessons ll ON cc.content_type = 'learn' AND ll.id = cc.content_id
  LEFT JOIN decks d ON cc.content_type = 'deck' AND d.id = cc.content_id
  LEFT JOIN questions q ON cc.content_type = 'question' AND q.id = cc.content_id
  LEFT JOIN lessons l ON cc.content_type = 'lesson' AND l.id = cc.content_id
  LEFT JOIN tracks t ON t.id = coalesce(a.track_id, ll.track_id, d.track_id, q.track_id, l.track_id)
`

async function personalContent(env: Env, id: string): Promise<ConceptContent[]> {
  return (await env.DB.prepare(`SELECT 'knowledge' AS content_type,k.source_id AS content_id,k.role,s.title,s.track_id,t.name AS track_name
    FROM knowledge_concept_links k JOIN knowledge_sources s ON s.id=k.source_id AND s.revision=k.revision LEFT JOIN tracks t ON t.id=s.track_id
    WHERE k.concept_id=?1 AND (?2=0 OR EXISTS(SELECT 1 FROM knowledge_safety ks WHERE ks.source_id=s.id AND ks.revision=s.revision AND ks.policy=?3)) ORDER BY s.title LIMIT 30`).bind(id, Number(env.KNOWLEDGE_CONTENT_POLICY !== 'off'), CONTENT_POLICY_VERSION).all<ConceptContent>()).results
}

conceptsApi.get('/concepts', async (c) => {
  const q = (c.req.query('q') ?? '').trim().slice(0, 100)
  const kind = (c.req.query('kind') ?? '').trim().slice(0, 40)
  const args: string[] = []
  const where: string[] = []
  if (q) {
    args.push(`%${q}%`)
    where.push(`(id LIKE ?${args.length} OR title LIKE ?${args.length} OR summary LIKE ?${args.length})`)
  }
  if (kind) {
    args.push(kind)
    where.push(`kind = ?${args.length}`)
  }
  const r = await c.env.DB.prepare(
    `SELECT id, title, kind, summary, aliases FROM concepts ${where.length ? `WHERE ${where.join(' AND ')}` : ''} ORDER BY title LIMIT 500`,
  ).bind(...args).all<ConceptRow>()
  const evidence = await loadConceptEvidence(c.env)
  return c.json(r.results.map((row) => ({ ...toSummary(row), evidence: evidence.get(row.id) })))
})

conceptsApi.get('/concepts/:namespace/:slug/content', async (c) => {
  const id = conceptId(c.req.param('namespace'), c.req.param('slug'))
  const exists = await c.env.DB.prepare('SELECT 1 FROM concepts WHERE id = ?1').bind(id).first()
  if (!exists) throw new HttpError(404, 'Không tìm thấy concept.')
  const r = await c.env.DB.prepare(
    `${CONTENT_SELECT} WHERE cc.concept_id = ?1 AND (cc.content_type != 'question' OR q.active = 1)
     ORDER BY cc.content_type, t.name, a.title, cc.content_id`,
  ).bind(id).all<ConceptContent>()
  return c.json([...r.results, ...await personalContent(c.env, id)])
})

conceptsApi.get('/concepts/:namespace/:slug', async (c) => {
  const id = conceptId(c.req.param('namespace'), c.req.param('slug'))
  const r = await c.env.DB.prepare('SELECT id, title, kind, summary, aliases FROM concepts WHERE id = ?1').bind(id).first<ConceptRow>()
  if (!r) throw new HttpError(404, 'Không tìm thấy concept.')
  const edges = await c.env.DB.prepare(
    `SELECT e.from_id, e.to_id, e.type, e.position, c.title AS title
     FROM concept_edges e JOIN concepts c ON c.id = CASE WHEN e.from_id = ?1 THEN e.to_id ELSE e.from_id END
     WHERE e.from_id = ?1 OR e.to_id = ?1 ORDER BY e.type, e.position, c.title`,
  ).bind(id).all<ConceptEdge & { title: string }>()
  const content = await c.env.DB.prepare(
    `${CONTENT_SELECT} WHERE cc.concept_id = ?1 AND (cc.content_type != 'question' OR q.active = 1) ORDER BY cc.content_type, t.name, title`,
  ).bind(id).all<ConceptContent>()
  const practice = await c.env.DB.prepare(`SELECT q.track_id, t.name AS track_name, count(DISTINCT q.id) AS questions
    FROM content_concepts cc JOIN questions q ON cc.content_type = 'question' AND cc.content_id = q.id
    JOIN tracks t ON t.id = q.track_id
    WHERE cc.concept_id = ?1 AND q.active = 1 AND q.type != 'essay'
    GROUP BY q.track_id, t.name ORDER BY questions DESC, t.name`)
    .bind(id).all<{ track_id: string; track_name: string; questions: number }>()
  const evidence = await loadConceptEvidence(c.env)
  const concept: Concept = { ...toSummary(r), evidence: evidence.get(id), edges: edges.results, content: content.results, practice: practice.results }
  concept.content.push(...await personalContent(c.env, id))
  const approvedEdges = (await c.env.DB.prepare(`SELECT DISTINCT e.from_id,e.to_id,e.type,0 AS position,c.title FROM knowledge_concept_edges e
    JOIN knowledge_sources s ON s.id=e.source_id AND s.revision=e.revision JOIN concepts c ON c.id=CASE WHEN e.from_id=?1 THEN e.to_id ELSE e.from_id END
    WHERE (e.from_id=?1 OR e.to_id=?1) AND (?2=0 OR EXISTS(SELECT 1 FROM knowledge_safety k WHERE k.source_id=s.id AND k.revision=s.revision AND k.policy=?3)) LIMIT 30`).bind(id, Number(c.env.KNOWLEDGE_CONTENT_POLICY !== 'off'), CONTENT_POLICY_VERSION).all<ConceptEdge & { title: string }>()).results
  for (const e of approvedEdges) if (!concept.edges.some((x) => x.from_id === e.from_id && x.to_id === e.to_id && x.type === e.type)) concept.edges.push(e)
  return c.json(concept)
})
