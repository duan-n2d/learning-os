import { Hono } from 'hono'
import type { LearnLesson, LearnSummary } from '../shared/types'
import { isLessonSearchTrack } from '../shared/lesson-chat'
import { type Env, HttpError, clampInt, parseJson } from './util'
import { searchLessonSteps } from './lesson-search'

export const learnApi = new Hono<{ Bindings: Env }>()

interface Row {
  id: string
  track_id: string
  track_name: string
  slug: string
  chapter: string
  position: number
  title: string
  level: string | null
  minutes: number
  summary: string
  steps: number
  step: number | null
  done: number | null
  checked?: string | null
  quiz_score?: number | null
  data?: string
}

const COLS = `l.id, l.track_id, t.name AS track_name, l.slug, l.chapter, l.position, l.title, l.level, l.minutes, l.summary, l.steps,
  p.step, p.done, p.quiz_score`
const FROM = `FROM learn_lessons l JOIN tracks t ON t.id = l.track_id LEFT JOIN learn_progress p ON p.lesson_id = l.id`

// The digest binds progress to the exact ordered curriculum emitted by GET.
async function lessonRevision(l: { steps: number; data?: string }): Promise<string> {
  const bytes = new TextEncoder().encode(JSON.stringify([l.steps, l.data ?? '']))
  return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), b => b.toString(16).padStart(2, '0')).join('')
}
const activeOnly = 'NOT EXISTS (SELECT 1 FROM lesson_revision_activation a WHERE a.old_id = l.id)'
async function assertWritable(db: Env['DB'], id: string) {
  if (await db.prepare('SELECT 1 FROM lesson_revision_activation WHERE old_id = ?1').bind(id).first()) throw new HttpError(409, 'Lesson archived. Open the current lesson.')
}
const staleLesson = () => new HttpError(409, 'Lesson content changed. Reload before saving progress.')

const toSummary = (r: Row): LearnSummary => ({
  id: r.id,
  track_id: r.track_id,
  track_name: r.track_name,
  slug: r.slug,
  chapter: r.chapter,
  position: r.position,
  title: r.title,
  level: r.level,
  minutes: r.minutes,
  summary: r.summary,
  steps: r.steps,
  step: r.step ?? 0,
  done: !!r.done,
  started: r.step != null,
  quiz_score: r.quiz_score ?? null,
})

learnApi.get('/learn', async (c) => {
  const track = c.req.query('track') || null
  const rows = await c.env.DB.prepare(`SELECT ${COLS} ${FROM} ${track ? 'WHERE l.track_id = ?1 AND ' : 'WHERE '}${activeOnly} ORDER BY t.created_at, l.track_id, l.position, l.title`)
    .bind(...(track ? [track] : []))
    .all<Row>()
  return c.json(rows.results.map(toSummary))
})

learnApi.get('/learn/search', async (c) => {
  const track = c.req.query('track')
  if (track !== undefined && !isLessonSearchTrack(track)) throw new HttpError(400, 'Khóa học này chưa hỗ trợ tìm theo bước.')
  const results = await searchLessonSteps(c.env, c.req.query('q') ?? '', track ?? null)
  return c.json(results.map(({ hit }) => hit))
})

learnApi.get('/learn/:track/:slug', async (c) => {
  const id = `${c.req.param('track')}/${c.req.param('slug')}`
  const r = await c.env.DB.prepare(`SELECT ${COLS}, p.checked, l.data ${FROM} WHERE l.id = ?1`).bind(id).first<Row>()
  if (!r) throw new HttpError(404, 'Không tìm thấy bài học này.')
  const siblings = (
    await c.env.DB.prepare('SELECT l.id, l.title FROM learn_lessons l WHERE track_id = ?1 AND NOT EXISTS(SELECT 1 FROM lesson_revision_activation a WHERE a.old_id=l.id) ORDER BY position, title').bind(r.track_id).all<{ id: string; title: string }>()
  ).results
  const i = siblings.findIndex((s) => s.id === id)
  const d = parseJson<Record<string, unknown>>(r.data, {})
  const out: LearnLesson = {
    ...toSummary(r),
    revision: await lessonRevision(r),
    learn: (d.learn as string[]) ?? [],
    diagram: (d.diagram as LearnLesson['diagram']) ?? null,
    stepList: (d.steps as LearnLesson['stepList']) ?? [],
    check: (d.check as LearnLesson['check']) ?? [],
    checked: parseJson<number[]>(r.checked, []),
    quiz_score: r.quiz_score ?? null,
    prev: i > 0 ? siblings[i - 1] : null,
    next: i >= 0 && i < siblings.length - 1 ? siblings[i + 1] : null,
  }
  return c.json(out)
})

learnApi.get('/learn/:track/:slug/attempts', async (c) => {
  const id = `${c.req.param('track')}/${c.req.param('slug')}`
  const exists = await c.env.DB.prepare('SELECT 1 FROM learn_lessons WHERE id = ?1').bind(id).first()
  if (!exists) throw new HttpError(404, 'Không tìm thấy bài học này.')
  const rows = await c.env.DB.prepare('SELECT id, response, reflection, self_scores, rubric_version, created_at FROM practice_attempts WHERE lesson_id = ?1 ORDER BY id DESC LIMIT 20').bind(id).all<{ id: number; response: string; reflection: string; self_scores: string | null; rubric_version: string | null; created_at: number }>()
  return c.json(rows.results.map((row) => ({ ...row, self_scores: parseJson<number[] | null>(row.self_scores, null) })))
})

learnApi.post('/learn/:track/:slug/attempts', async (c) => {
  const id = `${c.req.param('track')}/${c.req.param('slug')}`
  const exists = await c.env.DB.prepare('SELECT steps, data FROM learn_lessons WHERE id = ?1').bind(id).first<{steps:number;data:string}>()
  if (!exists) throw new HttpError(404, 'Không tìm thấy bài học này.')
  await assertWritable(c.env.DB, id)
  let b: Record<string, unknown>
  try { b = await c.req.json() as Record<string, unknown> }
  catch { throw new HttpError(400, 'Dữ liệu gửi lên không phải JSON hợp lệ.') }
  if (b.revision !== undefined && b.revision !== await lessonRevision(exists)) throw staleLesson()
  const response = typeof b.response === 'string' ? b.response.trim() : ''
  const reflection = typeof b.reflection === 'string' ? b.reflection.trim() : ''
  if (!response || response.length > 8000 || reflection.length > 2000) throw new HttpError(400, 'Bài làm cần có nội dung và không vượt giới hạn ký tự.')
  const scores = b.self_scores
  if (!Array.isArray(scores) || scores.length !== 4 || scores.some((score) => !Number.isInteger(score) || score < 0 || score > 2)) throw new HttpError(400, 'Hãy tự đánh giá đủ bốn tiêu chí, mỗi tiêu chí từ 0 đến 2.')
  const rubric = ['en', 'fr', 'de', 'zh'].includes(c.req.param('track')) ? 'language-v1' : 'technical-v1'
  const now = Date.now()
  const result = await c.env.DB.prepare('INSERT INTO practice_attempts (lesson_id, response, reflection, self_scores, rubric_version, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6)').bind(id, response, reflection, JSON.stringify(scores), rubric, now).run().catch(async error => { await assertWritable(c.env.DB,id); throw error })
  return c.json({ id: result.meta.last_row_id, response, reflection, self_scores: scores, rubric_version: rubric, created_at: now }, 201)
})

/** Remember where the learner is, the ticked "you will learn" items, the quiz score, and whether the lesson is finished. */
learnApi.put('/learn/:track/:slug/progress', async (c) => {
  const id = `${c.req.param('track')}/${c.req.param('slug')}`
  const l = await c.env.DB.prepare('SELECT steps, data FROM learn_lessons WHERE id = ?1').bind(id).first<{ steps: number; data: string }>()
  if (!l) throw new HttpError(404, 'Không tìm thấy bài học này.')
  await assertWritable(c.env.DB, id)
  let b: Record<string, unknown> = {}
  try {
    b = (await c.req.json()) as Record<string, unknown>
  } catch {
    throw new HttpError(400, 'Dữ liệu gửi lên không phải JSON hợp lệ.')
  }
  // Allow legacy clients only while curricular identities remain immutable.
  // Activation of changed content requires a version-aware rollback floor.
  if (b.revision !== undefined && b.revision !== await lessonRevision(l)) throw staleLesson()
  const step = clampInt(b.step, 0, Math.max(0, l.steps - 1), 0)
  const done = b.done === true ? 1 : b.done === false ? 0 : null
  const checked = Array.isArray(b.checked) ? JSON.stringify(b.checked.filter((n): n is number => Number.isInteger(n)).slice(0, 12)) : null
  const quiz = b.quiz_score == null ? null : clampInt(b.quiz_score, 0, 100, 0)
  const result = await c.env.DB.prepare(
    `INSERT INTO learn_progress (lesson_id, step, done, checked, quiz_score, updated_at) SELECT ?1, ?2, coalesce(?3, 0), coalesce(?4, '[]'), ?5, ?6
     FROM learn_lessons WHERE id = ?1 AND data = ?7 AND steps = ?8
     ON CONFLICT(lesson_id) DO UPDATE SET step = max(learn_progress.step, excluded.step),
       done = coalesce(?3, learn_progress.done), checked = coalesce(?4, learn_progress.checked),
       quiz_score = coalesce(?5, learn_progress.quiz_score), updated_at = excluded.updated_at
     WHERE learn_progress.step < excluded.step OR learn_progress.done IS NOT coalesce(?3, learn_progress.done)
       OR learn_progress.checked IS NOT coalesce(?4, learn_progress.checked)
       OR learn_progress.quiz_score IS NOT coalesce(?5, learn_progress.quiz_score)`,
  )
    .bind(id, step, done, checked, quiz, Date.now(), l.data, l.steps)
    .run().catch(async error => { await assertWritable(c.env.DB,id); throw error })
  if (result.meta.changes === 0) {
    // Zero writes can be a genuine replay or a concurrent content change.
    const current = await c.env.DB.prepare('SELECT steps, data FROM learn_lessons WHERE id = ?1').bind(id).first<{ steps: number; data: string }>()
    if (!current || current.data !== l.data || current.steps !== l.steps) throw staleLesson()
  }
  return c.json({ ok: true })
})
