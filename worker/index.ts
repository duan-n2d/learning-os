import { readRestoreBackup, validateRestoreBackup } from './restore-backup'
import { assertCardNotRetired, activeCardIdentityPredicate } from './card-identity'
import { assessmentApi } from './assessment'
import { Hono } from 'hono'
import type { Card, ConceptSummary, DeckSummary, DomainStat, ExamBlueprint, Track, TrackDetail, TrackSummary, BankQuestion } from '../shared/types'
import { aiStatus, saveOrder, saveProvider, testProvider, explain, generateCards, generateQuestions, validateQuestion, type TrackCtx } from './ai'
import { checkAnswer, createExam, essayAttempts, getExam, listExams, regradeEssay, saveAnswer, submitExam } from './exam'
import { planApi } from './plan'
import { libraryApi } from './library'
import { uploadsApi } from './uploads'
import { wordsApi } from './words'
import { learnApi } from './learn'
import { monthApi } from './month'
import { chatApi } from './chat'
import { conceptsApi } from './concepts'
import { loadConceptEvidence } from './concept-evidence'
import { knowledgeApi } from './knowledge'
import { brainApi } from './brain'
import { knowledgeGraphApi } from './knowledge-graph'
import { learningApi } from './learning'
import { contentPolicyApi } from './content-policy'
import { knowledgeImagesApi } from './knowledge-images'
import { d1Usage, d1UsageApi, shouldLogD1UsageAlert } from './d1-usage'
import { knowledgeImportApi, consumeKnowledgeQueue, recoverKnowledgeImports } from './knowledge-import'
import { semanticApi, recoverSemantic } from './semantic'
import { buildQueue, resetCard, reviewCard } from './srs'
import { type Env, HttpError, clampInt, getSettings, optStr, parseJson, slug, str, uid } from './util'

import { isD1QuotaError, noteD1Quota, storageState, backgroundPaused, storageUnavailableMessage } from './storage-pressure'

const app = new Hono<{ Bindings: Env }>().basePath('/api')

app.onError((err, c) => {
  if (isD1QuotaError(err)) {
    noteD1Quota(c.env)
    c.header('Retry-After', '60')
    c.header('Cache-Control', 'no-store')
    console.warn('storage_quota_exceeded', { method: c.req.method, path: c.req.routePath })
    return c.json({ error: storageUnavailableMessage, code: 'D1_QUOTA_EXCEEDED', ...storageState(c.env) }, 503)
  }
  if (err instanceof HttpError) return c.json({ error: err.message }, err.status as 400)
  console.error(err)
  return c.json({ error: `Lỗi máy chủ: ${err instanceof Error ? err.message : String(err)}` }, 500)
})
app.notFound((c) => c.json({ error: 'Không có API này' }, 404))

app.get('/health', (c) => c.json({ ok: true }))

// ---------- Auth: single learner, bearer token ----------
app.use('*', async (c, next) => {
  if (c.req.path === '/api/health') return next()
  const expected = c.env.APP_TOKEN
  if (!expected) throw new HttpError(500, 'Máy chủ chưa đặt APP_TOKEN. Chạy: npx wrangler secret put APP_TOKEN')
  const got = (c.req.header('authorization') ?? '').replace(/^Bearer\s+/i, '')
  const enc = new TextEncoder()
  const a = enc.encode(got)
  const b = enc.encode(expected)
  const same = a.byteLength === b.byteLength && (crypto.subtle as unknown as { timingSafeEqual(x: ArrayBuffer | Uint8Array, y: ArrayBuffer | Uint8Array): boolean }).timingSafeEqual(a, b)
  if (!same) throw new HttpError(401, 'Mã truy cập không đúng.')
  await next()
})

app.use('*', async (c, next) => {
  if (['/api/health', '/api/auth/check', '/api/storage/status', '/api/storage/usage', '/api/knowledge/image'].includes(c.req.path)) return next()
  const state = storageState(c.env)
  const paused = state.writes_paused && !['GET', 'HEAD', 'OPTIONS'].includes(c.req.method)
  if (state.quota_cooldown || paused) {
    c.header('Retry-After', String(state.retry_after || 60))
    c.header('Cache-Control', 'no-store')
    return c.json({ error: state.quota_cooldown ? storageUnavailableMessage : 'Hệ thống đang tạm dừng ghi dữ liệu. Giữ bản nháp và thử lại sau.', code: state.quota_cooldown ? 'D1_QUOTA_EXCEEDED' : 'D1_WRITES_PAUSED', ...state }, 503)
  }
  return next()
})
app.get('/storage/status', (c) => { c.header('Cache-Control', 'no-store'); return c.json(storageState(c.env)) })

app.get('/auth/check', (c) => c.json({ ok: true }))
app.route('/', planApi)
app.route('/', libraryApi)
app.route('/', uploadsApi)
app.route('/', wordsApi)
app.route('/', learnApi)
app.route('/', monthApi)
app.route('/', chatApi)
app.route('/', conceptsApi)
app.route('/', knowledgeApi)
app.route('/', knowledgeGraphApi)
app.route('/', learningApi)
app.route('/', contentPolicyApi)
app.route('/', knowledgeImagesApi)
app.route('/', d1UsageApi)
app.route('/', assessmentApi)
app.route('/', brainApi)
app.route('/', knowledgeImportApi)
app.route('/', semanticApi)

async function body<T = Record<string, unknown>>(c: { req: { json(): Promise<unknown> } }): Promise<T> {
  try {
    return (await c.req.json()) as T
  } catch {
    throw new HttpError(400, 'Dữ liệu gửi lên không phải JSON hợp lệ.')
  }
}

// ---------- Tracks ----------
interface TrackRow {
  id: string
  kind: Track['kind']
  name: string
  description: string
  lang: string | null
  exam: string | null
}

function toTrack(r: TrackRow): Track {
  return { id: r.id, kind: r.kind, name: r.name, description: r.description, lang: r.lang, exam: parseJson<ExamBlueprint | null>(r.exam, null) }
}

async function trackSummaries(env: Env): Promise<TrackSummary[]> {
  const now = Date.now()
  const r = await env.DB.prepare(
    `SELECT t.*,
       (SELECT count(*) FROM cards c JOIN decks d ON d.id = c.deck_id WHERE d.track_id = t.id AND c.suspended = 0 AND ${activeCardIdentityPredicate}) AS cards,
       (SELECT count(*) FROM cards c JOIN decks d ON d.id = c.deck_id JOIN card_state cs ON cs.card_id = c.id
          WHERE d.track_id = t.id AND c.suspended = 0 AND ${activeCardIdentityPredicate} AND cs.due <= ?1) AS due,
       (SELECT count(*) FROM cards c JOIN decks d ON d.id = c.deck_id LEFT JOIN card_state cs ON cs.card_id = c.id
          WHERE d.track_id = t.id AND c.suspended = 0 AND ${activeCardIdentityPredicate} AND cs.card_id IS NULL) AS new_available,
       (SELECT count(*) FROM questions q WHERE q.track_id = t.id AND q.active = 1) AS questions,
       (SELECT count(*) FROM learn_lessons ll WHERE ll.track_id = t.id) AS learn_total,
       (SELECT count(*) FROM track_plans tp WHERE tp.track_id = t.id) AS has_plan,
       (SELECT count(*) FROM learn_lessons ll JOIN learn_progress lp ON lp.lesson_id = ll.id WHERE ll.track_id = t.id AND lp.done = 1) AS learn_done,
       (SELECT count(*) FROM lessons l WHERE l.track_id = t.id) AS lessons_total,
       (SELECT count(*) FROM lessons l JOIN lesson_progress lp ON lp.lesson_id = l.id
          WHERE l.track_id = t.id AND lp.status = 'mastered') AS lessons_mastered,
       (SELECT count(*) FROM lessons l JOIN lesson_progress lp ON lp.lesson_id = l.id
          WHERE l.track_id = t.id AND lp.status = 'learning') AS lessons_learning
     FROM tracks t
     ORDER BY CASE t.kind WHEN 'language' THEN 0 WHEN 'tech' THEN 1 ELSE 2 END, t.created_at, t.name`,
  )
    .bind(now)
    .all<TrackRow & { cards: number; due: number; new_available: number; questions: number; learn_total: number; has_plan: number; learn_done: number; lessons_total: number; lessons_mastered: number; lessons_learning: number }>()
  return r.results.map((t) => ({
    ...toTrack(t),
    cards: t.cards,
    due: t.due,
    new_available: t.new_available,
    questions: t.questions,
    learn_total: t.learn_total,
    has_plan: t.has_plan > 0,
    learn_done: t.learn_done,
    lessons_total: t.lessons_total,
    lessons_mastered: t.lessons_mastered,
    lessons_learning: t.lessons_learning,
  }))
}

function parseBlueprint(v: unknown): ExamBlueprint | null {
  if (!v || typeof v !== 'object') return null
  const o = v as Record<string, unknown>
  const domains = Array.isArray(o.domains)
    ? (o.domains as Record<string, unknown>[])
        .map((d) => ({ id: slug(str(d.id) || str(d.name)), name: str(d.name, 200) || str(d.id), weight: Math.max(0, Number(d.weight) || 1) }))
        .filter((d) => d.id)
    : []
  return {
    title: str(o.title, 200) || 'Thi thử',
    questions: clampInt(o.questions, 1, 300, 40),
    minutes: clampInt(o.minutes, 1, 600, 60),
    pass_pct: clampInt(o.pass_pct, 1, 100, 70),
    domains,
  }
}

app.get('/tracks', async (c) => c.json(await trackSummaries(c.env)))

app.post('/tracks', async (c) => {
  const b = await body(c)
  const name = str(b.name, 200)
  if (!name) throw new HttpError(400, 'Cần đặt tên cho track.')
  const kind = ['language', 'tech', 'cert'].includes(String(b.kind)) ? (b.kind as Track['kind']) : 'tech'
  const id = slug(str(b.id) || name) || uid('t')
  const exists = await c.env.DB.prepare('SELECT 1 FROM tracks WHERE id = ?1').bind(id).first()
  if (exists) throw new HttpError(409, `Đã có track với mã "${id}". Chọn tên khác.`)
  await c.env.DB.prepare('INSERT INTO tracks (id, kind, name, description, lang, exam, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)')
    .bind(id, kind, name, str(b.description, 2000), optStr(b.lang, 20), JSON.stringify(parseBlueprint(b.exam)), Date.now())
    .run()
  return c.json({ id })
})

app.put('/tracks/:id', async (c) => {
  const b = await body(c)
  const id = c.req.param('id')
  const r = await c.env.DB.prepare(
    `UPDATE tracks SET name = COALESCE(?2, name), description = COALESCE(?3, description), lang = COALESCE(?4, lang),
       exam = COALESCE(?5, exam) WHERE id = ?1`,
  )
    .bind(id, optStr(b.name, 200), typeof b.description === 'string' ? b.description : null, optStr(b.lang, 20), b.exam ? JSON.stringify(parseBlueprint(b.exam)) : null)
    .run()
  if (!r.meta.changes) throw new HttpError(404, 'Không tìm thấy track')
  return c.json({ ok: true })
})

app.delete('/tracks/:id', async (c) => {
  await c.env.DB.prepare('DELETE FROM tracks WHERE id = ?1').bind(c.req.param('id')).run()
  return c.json({ ok: true })
})

async function getTrackRow(env: Env, id: string): Promise<TrackRow> {
  const t = await env.DB.prepare('SELECT * FROM tracks WHERE id = ?1').bind(id).first<TrackRow>()
  if (!t) throw new HttpError(404, 'Không tìm thấy track')
  return t
}

app.get('/tracks/:id', async (c) => {
  const env = c.env
  const t = await getTrackRow(env, c.req.param('id'))
  const track = toTrack(t)
  const now = Date.now()
  const decks = await env.DB.prepare(
    `SELECT d.id, d.track_id, d.name, d.description,
       count(c.id) AS cards,
       sum(CASE WHEN cs.due <= ?2 THEN 1 ELSE 0 END) AS due,
       sum(CASE WHEN c.id IS NOT NULL AND cs.card_id IS NULL THEN 1 ELSE 0 END) AS new_cards
     FROM decks d LEFT JOIN cards c ON c.deck_id = d.id AND c.suspended = 0 AND ${activeCardIdentityPredicate}
     LEFT JOIN card_state cs ON cs.card_id = c.id
     WHERE d.track_id = ?1 GROUP BY d.id ORDER BY d.source = 'mistake', d.created_at, d.id`,
  )
    .bind(t.id, now)
    .all<DeckSummary>()
  const stats = await env.DB.prepare(
    `SELECT q.domain AS id, count(DISTINCT q.id) AS questions,
       count(ea.question_id) AS attempts, coalesce(sum(ea.correct), 0) AS correct
     FROM questions q LEFT JOIN exam_answers ea ON ea.question_id = q.id AND ea.correct IS NOT NULL
     WHERE q.track_id = ?1 AND q.active = 1 GROUP BY q.domain`,
  )
    .bind(t.id)
    .all<{ id: string; questions: number; attempts: number; correct: number }>()
  const byId = new Map(stats.results.map((s) => [s.id, s]))
  const domains: DomainStat[] = (track.exam?.domains ?? []).map((d) => {
    const s = byId.get(d.id)
    byId.delete(d.id)
    return { id: d.id, name: d.name, questions: s?.questions ?? 0, attempts: s?.attempts ?? 0, correct: s?.correct ?? 0 }
  })
  for (const s of byId.values()) domains.push({ id: s.id, name: s.id, questions: s.questions, attempts: s.attempts, correct: s.correct })
  const concepts = await env.DB.prepare(
    `SELECT DISTINCT c.id, c.title, c.kind, c.summary, c.aliases
     FROM content_concepts cc
     JOIN concepts c ON c.id = cc.concept_id
     LEFT JOIN articles a ON cc.content_type = 'article' AND a.id = cc.content_id
     LEFT JOIN learn_lessons ll ON cc.content_type = 'learn' AND ll.id = cc.content_id
     LEFT JOIN decks d ON cc.content_type = 'deck' AND d.id = cc.content_id
     LEFT JOIN questions q ON cc.content_type = 'question' AND q.id = cc.content_id
     LEFT JOIN lessons l ON cc.content_type = 'lesson' AND l.id = cc.content_id
     WHERE coalesce(a.track_id, ll.track_id, d.track_id, q.track_id, l.track_id) = ?1
     ORDER BY c.kind, c.title`,
  ).bind(t.id).all<Omit<ConceptSummary, 'aliases'> & { aliases: string }>()
  const conceptEvidence = await loadConceptEvidence(env)
  const detail: TrackDetail = {
    track,
    decks: decks.results.map((d) => ({ ...d, due: d.due ?? 0, new_cards: d.new_cards ?? 0 })),
    domains,
    exams: await listExams(env, t.id, 10),
    concepts: concepts.results.map((concept) => ({ ...concept, aliases: parseJson<string[]>(concept.aliases, []), evidence: conceptEvidence.get(concept.id) })),
  }
  return c.json(detail)
})

// ---------- Decks & cards ----------
interface CardRow {
  id: string
  deck_id: string
  front: string
  back: string
  reading: string | null
  han_viet: string | null
  example: string | null
  tags: string
  source: string
  suspended: number
  due: number | null
  state: number | null
}

const toCard = (r: CardRow): Card => ({ ...r, tags: parseJson<string[]>(r.tags, []), suspended: !!r.suspended })

app.post('/decks', async (c) => {
  const b = await body(c)
  await getTrackRow(c.env, str(b.track_id))
  const name = str(b.name, 200)
  if (!name) throw new HttpError(400, 'Cần đặt tên cho bộ thẻ.')
  const id = uid('d')
  await c.env.DB.prepare('INSERT INTO decks (id, track_id, name, description, created_at) VALUES (?1, ?2, ?3, ?4, ?5)')
    .bind(id, str(b.track_id), name, str(b.description, 1000), Date.now())
    .run()
  return c.json({ id })
})

app.get('/decks/:id', async (c) => {
  const d = await c.env.DB.prepare('SELECT * FROM decks WHERE id = ?1').bind(c.req.param('id')).first<{ id: string; track_id: string; name: string; description: string }>()
  if (!d) throw new HttpError(404, 'Không tìm thấy bộ thẻ')
  const track = toTrack(await getTrackRow(c.env, d.track_id))
  const cards = await c.env.DB.prepare(
    `SELECT c.id, c.deck_id, c.front, c.back, c.reading, c.han_viet, c.example, c.tags, c.source, c.suspended, cs.due, cs.state
     FROM cards c LEFT JOIN card_state cs ON cs.card_id = c.id WHERE c.deck_id = ?1 AND ${activeCardIdentityPredicate} ORDER BY c.position, c.created_at`,
  )
    .bind(d.id)
    .all<CardRow>()
  return c.json({ deck: d, track, cards: cards.results.map(toCard) })
})

app.put('/decks/:id', async (c) => {
  const b = await body(c)
  await c.env.DB.prepare('UPDATE decks SET name = COALESCE(?2, name), description = COALESCE(?3, description) WHERE id = ?1')
    .bind(c.req.param('id'), optStr(b.name, 200), typeof b.description === 'string' ? b.description : null)
    .run()
  return c.json({ ok: true })
})

app.delete('/decks/:id', async (c) => {
  await c.env.DB.prepare('DELETE FROM decks WHERE id = ?1').bind(c.req.param('id')).run()
  return c.json({ ok: true })
})

async function insertCards(env: Env, deckId: string, cards: { front: string; back: string; reading: string | null; han_viet?: string | null; example: string | null; tags: string[] }[], source: string) {
  const pos = await env.DB.prepare('SELECT coalesce(max(position), 0) AS p FROM cards WHERE deck_id = ?1').bind(deckId).first<{ p: number }>()
  const now = Date.now()
  const ids: string[] = []
  const stmts = cards.map((card, i) => {
    const id = uid('c')
    ids.push(id)
    return env.DB.prepare(
      'INSERT INTO cards (id, deck_id, front, back, reading, han_viet, example, tags, position, source, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11)',
    ).bind(id, deckId, card.front, card.back, card.reading, card.han_viet ?? null, card.example, JSON.stringify(card.tags), (pos?.p ?? 0) + i + 1, source, now)
  })
  if (stmts.length) await env.DB.batch(stmts)
  return ids
}

app.post('/cards', async (c) => {
  const b = await body(c)
  const deckId = str(b.deck_id)
  const deck = await c.env.DB.prepare('SELECT id FROM decks WHERE id = ?1').bind(deckId).first()
  if (!deck) throw new HttpError(404, 'Không tìm thấy bộ thẻ')
  const front = str(b.front, 2000)
  const back = str(b.back, 5000)
  if (!front || !back) throw new HttpError(400, 'Thẻ cần có cả mặt trước và mặt sau.')
  const tags = Array.isArray(b.tags) ? b.tags.filter((t): t is string => typeof t === 'string') : []
  const [id] = await insertCards(c.env, deckId, [{ front, back, reading: optStr(b.reading), han_viet: optStr(b.han_viet), example: optStr(b.example), tags }], 'user')
  return c.json({ id })
})

app.put('/cards/:id', async (c) => {
  await assertCardNotRetired(c.env, c.req.param('id'))
  const b = await body(c)
  const r = await c.env.DB.prepare(
    `UPDATE cards SET front = COALESCE(?2, front), back = COALESCE(?3, back), reading = ?4, example = ?5,
       suspended = COALESCE(?6, suspended), han_viet = ?7 WHERE id = ?1`,
  )
    .bind(c.req.param('id'), optStr(b.front, 2000), optStr(b.back, 5000), optStr(b.reading), optStr(b.example), typeof b.suspended === 'boolean' ? Number(b.suspended) : null, optStr(b.han_viet))
    .run()
  if (!r.meta.changes) throw new HttpError(404, 'Không tìm thấy thẻ')
  return c.json({ ok: true })
})

app.delete('/cards/:id', async (c) => {
  await assertCardNotRetired(c.env, c.req.param('id'))
  await c.env.DB.prepare('DELETE FROM cards WHERE id = ?1').bind(c.req.param('id')).run()
  return c.json({ ok: true })
})

app.post('/cards/:id/reset', async (c) => {
  await resetCard(c.env, c.req.param('id'))
  return c.json({ ok: true })
})

// ---------- Review ----------
app.get('/review/queue', async (c) => {
  const q = c.req.query()
  return c.json(
    await buildQueue(c.env, {
      track: q.track || undefined,
      deck: q.deck || undefined,
      limit: clampInt(q.limit, 1, 500, 200),
      extraNew: clampInt(q.extra_new, 0, 200, 0),
    }),
  )
})

app.post('/review/:cardId', async (c) => {
  const b = await body(c)
  const dur = b.duration_ms == null ? null : clampInt(b.duration_ms, 0, 3_600_000, 0)
  return c.json(await reviewCard(c.env, c.req.param('cardId'), Number(b.rating), dur))
})

// ---------- Question bank ----------
interface QuestionRow {
  id: string
  domain: string
  type: BankQuestion['type']
  stem: string
  options: string | null
  answer: string
  explanation: string
  difficulty: number
  source: string
  attempts: number
  correct: number
}

app.get('/tracks/:id/questions', async (c) => {
  const domain = c.req.query('domain') || null
  const r = await c.env.DB.prepare(
    `SELECT q.id, q.domain, q.type, q.stem, q.options, q.answer, q.explanation, q.difficulty, q.source,
       count(ea.question_id) AS attempts, coalesce(sum(ea.correct), 0) AS correct
     FROM questions q LEFT JOIN exam_answers ea ON ea.question_id = q.id AND ea.correct IS NOT NULL
     WHERE q.track_id = ?1 AND q.active = 1 AND (?2 IS NULL OR q.domain = ?2)
     GROUP BY q.id ORDER BY q.domain, q.created_at`,
  )
    .bind(c.req.param('id'), domain)
    .all<QuestionRow>()
  const out: BankQuestion[] = r.results.map((q) => ({
    ...q,
    options: parseJson<string[] | null>(q.options, null),
    answer: parseJson<unknown>(q.answer, q.answer),
  }))
  return c.json(out)
})

async function insertQuestions(env: Env, trackId: string, domain: string, qs: { type: string; stem: string; options: string[] | null; answer: unknown; explanation: string; difficulty: number }[], source: string) {
  const now = Date.now()
  const stmts = qs.map((q) =>
    env.DB.prepare(
      'INSERT INTO questions (id, track_id, domain, type, stem, options, answer, explanation, difficulty, source, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11)',
    ).bind(uid('q'), trackId, domain, q.type, q.stem, q.options ? JSON.stringify(q.options) : null, JSON.stringify(q.answer), q.explanation, q.difficulty, source, now),
  )
  if (stmts.length) await env.DB.batch(stmts)
  return stmts.length
}

app.post('/questions', async (c) => {
  const b = await body(c)
  const t = await getTrackRow(c.env, str(b.track_id))
  const domain = slug(str(b.domain)) || 'general'
  if (b.type === 'essay') {
    const stem = str(b.stem)
    if (!stem) throw new HttpError(400, 'Cần nội dung đề bài.')
    await insertQuestions(c.env, t.id, domain, [{ type: 'essay', stem, options: null, answer: str(b.answer) || 'Task response, coherence, vocabulary, grammar.', explanation: str(b.explanation), difficulty: clampInt(b.difficulty, 1, 3, 2) }], 'user')
    return c.json({ ok: true })
  }
  const v = validateQuestion(b, true)
  if (!v) throw new HttpError(400, 'Câu hỏi chưa hợp lệ: kiểm tra loại câu, các lựa chọn và đáp án.')
  await insertQuestions(c.env, t.id, domain, [{ ...v, difficulty: clampInt(b.difficulty, 1, 3, 2) }], 'user')
  return c.json({ ok: true })
})

app.delete('/questions/:id', async (c) => {
  // Soft delete: keep attempt history intact.
  await c.env.DB.prepare('UPDATE questions SET active = 0 WHERE id = ?1').bind(c.req.param('id')).run()
  return c.json({ ok: true })
})

// ---------- Exams ----------
app.get('/exams', async (c) => c.json(await listExams(c.env, c.req.query('track') || undefined, 100)))
app.post('/exams', async (c) => c.json(await createExam(c.env, await body(c))))
app.get('/exams/:id', async (c) => c.json(await getExam(c.env, c.req.param('id'))))
app.put('/exams/:id/answers/:qid', async (c) => c.json(await saveAnswer(c.env, c.req.param('id'), c.req.param('qid'), await body(c))))
app.post('/exams/:id/check/:qid', async (c) => {
  const b = await body(c)
  return c.json(await checkAnswer(c.env, c.req.param('id'), c.req.param('qid'), b.response))
})
app.post('/exams/:id/submit', async (c) => c.json(await submitExam(c.env, c.req.param('id'))))
app.post('/exams/:id/regrade/:qid', async (c) => c.json(await regradeEssay(c.env, c.req.param('id'), c.req.param('qid'))))
app.get('/questions/:id/attempts', async (c) => c.json(await essayAttempts(c.env, c.req.param('id'))))

// ---------- AI ----------
const trackCtx = (t: TrackRow): TrackCtx => ({ id: t.id, kind: t.kind, name: t.name, description: t.description, lang: t.lang })

app.get('/ai/status', async (c) => c.json(await aiStatus(c.env)))
app.put('/ai/providers/:id', async (c) => {
  await saveProvider(c.env, c.req.param('id'), await body(c))
  return c.json(await aiStatus(c.env))
})
app.post('/ai/providers/:id/test', async (c) => c.json(await testProvider(c.env, c.req.param('id'))))
app.put('/ai/order', async (c) => {
  await saveOrder(c.env, (await body(c)).order)
  return c.json(await aiStatus(c.env))
})

app.post('/ai/cards', async (c) => {
  const b = await body(c)
  const deck = await c.env.DB.prepare('SELECT id, track_id, name FROM decks WHERE id = ?1').bind(str(b.deck_id)).first<{ id: string; track_id: string; name: string }>()
  if (!deck) throw new HttpError(404, 'Không tìm thấy bộ thẻ')
  const t = await getTrackRow(c.env, deck.track_id)
  const existing = await c.env.DB.prepare('SELECT front FROM cards c JOIN decks d ON d.id = c.deck_id WHERE d.track_id = ?1 ORDER BY c.created_at DESC LIMIT 300')
    .bind(t.id)
    .all<{ front: string }>()
  const cards = await generateCards(c.env, {
    track: trackCtx(t),
    deckName: deck.name,
    topic: str(b.topic, 500),
    notes: str(b.notes, 6000),
    count: clampInt(b.count, 1, 30, 10),
    existing: existing.results.map((r) => r.front),
  })
  await insertCards(c.env, deck.id, cards, 'ai')
  return c.json({ added: cards.length, cards })
})

app.post('/ai/questions', async (c) => {
  const b = await body(c)
  const t = await getTrackRow(c.env, str(b.track_id))
  const track = toTrack(t)
  const domainId = slug(str(b.domain)) || 'general'
  const domain = track.exam?.domains.find((d) => d.id === domainId) ?? { id: domainId, name: str(b.domain) || domainId }
  const existing = await c.env.DB.prepare('SELECT stem FROM questions WHERE track_id = ?1 AND domain = ?2 AND active = 1 ORDER BY created_at DESC LIMIT 60')
    .bind(t.id, domain.id)
    .all<{ stem: string }>()
  const qs = await generateQuestions(c.env, {
    track: trackCtx(t),
    domain,
    count: clampInt(b.count, 1, 15, 5),
    difficulty: clampInt(b.difficulty, 1, 3, 2),
    topic: str(b.topic, 500),
    existing: existing.results.map((r) => r.stem),
  })
  const added = await insertQuestions(c.env, t.id, domain.id, qs, 'ai')
  return c.json({ added })
})

app.post('/ai/explain', async (c) => {
  const b = await body(c)
  let context = ''
  if (b.card_id) {
    const r = await c.env.DB.prepare(
      'SELECT c.front, c.back, c.reading, c.example, t.name AS track FROM cards c JOIN decks d ON d.id = c.deck_id JOIN tracks t ON t.id = d.track_id WHERE c.id = ?1',
    )
      .bind(str(b.card_id))
      .first<{ front: string; back: string; reading: string | null; example: string | null; track: string }>()
    if (!r) throw new HttpError(404, 'Không tìm thấy thẻ')
    context = `Course: ${r.track}\nFlashcard front: ${r.front}\nBack: ${r.back}${r.reading ? `\nReading: ${r.reading}` : ''}${r.example ? `\nExample: ${r.example}` : ''}`
  } else if (b.question_id) {
    const r = await c.env.DB.prepare('SELECT q.*, t.name AS track FROM questions q JOIN tracks t ON t.id = q.track_id WHERE q.id = ?1')
      .bind(str(b.question_id))
      .first<{ stem: string; options: string | null; answer: string; explanation: string; type: string; track: string }>()
    if (!r) throw new HttpError(404, 'Không tìm thấy câu hỏi')
    const opts = parseJson<string[]>(r.options, [])
    context =
      `Course: ${r.track}\nQuestion: ${r.stem}\n${opts.map((o, i) => `${'ABCDEFGH'[i]}. ${o}`).join('\n')}\n` +
      `Correct answer (0-based index or accepted text): ${r.answer}\nReference explanation: ${r.explanation}` +
      (b.user_answer != null ? `\nLearner answered: ${JSON.stringify(b.user_answer)}` : '')
  } else {
    context = str(b.context, 4000)
    if (!context) throw new HttpError(400, 'Cần card_id, question_id hoặc context.')
  }
  return c.json({ text: await explain(c.env, context, str(b.question, 1000)) })
})

// ---------- Settings, export, import ----------
app.get('/settings', async (c) => c.json(await getSettings(c.env)))
app.put('/settings', async (c) => {
  const b = await body(c)
  const stmts: D1PreparedStatement[] = []
  const put = (k: string, v: string) =>
    stmts.push(c.env.DB.prepare('INSERT INTO settings (key, value) VALUES (?1, ?2) ON CONFLICT(key) DO UPDATE SET value = ?2').bind(k, v))
  if (b.new_per_day !== undefined) put('new_per_day', String(clampInt(b.new_per_day, 0, 500, 20)))
  if (b.session_minutes !== undefined) put('session_minutes', String(clampInt(b.session_minutes, 5, 180, 25)))
  if (b.theme === 'system' || b.theme === 'light' || b.theme === 'dark') put('theme', b.theme)
  if (b.desired_retention !== undefined) put('desired_retention', String(Math.min(0.97, Math.max(0.7, Number(b.desired_retention) || 0.9))))
  if (stmts.length) await c.env.DB.batch(stmts)
  return c.json(await getSettings(c.env))
})

const TABLES = ['tracks', 'decks', 'cards', 'card_state', 'review_log', 'questions', 'exams', 'exam_answers', 'chapters', 'lessons', 'lesson_progress', 'focus_sessions', 'notes', 'weekly_reflections', 'goals', 'imports', 'articles', 'article_progress', 'learn_lessons', 'learn_progress', 'practice_attempts', 'chat_threads', 'chat_messages', 'chat_rate_limits', 'chat_feedback', 'settings', 'concepts', 'concept_edges', 'content_concepts', 'concept_name_keys', 'knowledge_sources', 'knowledge_revisions', 'knowledge_chunks', 'brain_runs', 'knowledge_import_jobs', 'knowledge_vector_jobs', 'knowledge_vector_ids', 'knowledge_link_proposals', 'knowledge_concept_links', 'knowledge_concept_edges', 'knowledge_safety'] as const

app.get('/export', async (c) => {
  // Read all exported tables in one D1 batch, rather than crossing commits.
  // Encrypted AI keys never leave the database, so backups stay key-free.
  const results = await c.env.DB.batch(TABLES.map(t => {
    const where = t === 'settings' ? " WHERE key NOT LIKE 'ai_key_%'" : ''
    return c.env.DB.prepare(`SELECT * FROM ${t}${where}`)
  }))
  const out: Record<string, unknown[]> = Object.fromEntries(TABLES.map((t, i) => [t, results[i].results]))
  return c.json({ version: 2, exported_at: new Date().toISOString(), tables: out })
})

app.post('/import', async (c) => {
  const b = await validateRestoreBackup(c.env.DB, TABLES, await readRestoreBackup(c.req.raw))
  // Bounded prototype for a fresh, offline staging database, never in-place.
  const protectedTables = [...TABLES, 'track_plans', 'ai_log', 'lesson_step_documents']
  const policyRequired = c.env.KNOWLEDGE_CONTENT_POLICY !== 'off'
  const lists = TABLES.map(t => ({
    t,
    list: policyRequired && t === 'knowledge_safety' ? [] :
      (b.tables[t] ?? []).filter(r => t !== 'settings' || !String(r.key).startsWith('ai_key_')),
  }))
  const rows = lists.reduce((n, x) => n + x.list.length, 0)
  // Conservative one-batch envelope; large imports need a separate offline path.
  // At most 41 schema reads, 44 emptiness reads, and one atomic batch per request.
  if (rows > 500) throw new HttpError(413, 'Backup exceeds atomic staging row limit.')
  for (const t of protectedTables) {
    if (await c.env.DB.prepare(`SELECT 1 FROM ${t} LIMIT 1`).first()) {
      throw new HttpError(409, 'Restore requires an empty staging database; no rows were imported.')
    }
  }
  const warnings = b.version === 1 ? ['Legacy backups may omit practice attempts; missing history cannot be recovered.'] : []
  // Vectorize is external to D1. A fresh staging restore must not inherit
  // consent, ready revisions, leases or vector IDs from another index.
  // Keep the original admission count above; skipping derived rows cannot
  // turn an oversized backup into an admissible inline restore.
  const isSemanticDerived = (t: typeof TABLES[number], r: Record<string, unknown>) =>
    t === 'knowledge_vector_jobs' || t === 'knowledge_vector_ids' ||
    (t === 'settings' && (r.key === 'knowledge_semantic_enabled' || r.key === 'knowledge_semantic_applied'))
  if (lists.some(({t,list}) => list.some(r => isSemanticDerived(t,r)))) {
    warnings.push('External semantic index and cloud consent were not restored; review content and explicitly opt in before rebuilding in an isolated index.')
  }
  // Recheck emptiness inside the write transaction. settings.value is NOT NULL,
  // so any prior writer makes the first statement fail, rolling back the batch.
  // On an empty store the statement inserts nothing. No permanent guard row.
  const occupied = protectedTables.map(t => `EXISTS(SELECT 1 FROM ${t})`).join(' OR ')
  const stmts = [c.env.DB.prepare(`INSERT INTO settings(key,value) SELECT '__restore_guard__',NULL WHERE ${occupied}`)]
  let importedRows = 0
  for (const {t,list} of lists) {
    for (const r of list) {
      if (isSemanticDerived(t,r)) continue
      importedRows++
      const cols = Object.keys(r)
      stmts.push(c.env.DB.prepare(`INSERT INTO ${t} (${cols.join(',')}) VALUES (${cols.map((_, j) => `?${j + 1}`).join(',')})`).bind(
        ...cols.map(k => r[k] as string | number | null),
      ))
    }
  }
  // One D1 batch is a transaction; FK/UNIQUE/CHECK failures roll back all writes.
  await c.env.DB.batch(stmts)
  return c.json({ rows: importedRows, warnings })
})

export { app }
export default {
  fetch: app.fetch,
  queue: consumeKnowledgeQueue,
  scheduled: (_event: ScheduledController, env: Env, ctx: ExecutionContext) => ctx.waitUntil((async () => {
    const usage = await d1Usage(env)
    if (shouldLogD1UsageAlert(env.DB, usage)) {
      console.warn('d1_usage_threshold', { day: usage.day, level: usage.level, reads: usage.reads, read_limit: usage.read_limit, writes: usage.writes, write_limit: usage.write_limit, reset_at: usage.reset_at, dedupe_scope: 'worker-isolate' })
    }
    if (backgroundPaused(env)) return
    try { await recoverKnowledgeImports(env); if (!backgroundPaused(env)) await recoverSemantic(env) }
    catch (e) { if (isD1QuotaError(e)) noteD1Quota(env); else throw e }
  })()),
} satisfies ExportedHandler<Env>
