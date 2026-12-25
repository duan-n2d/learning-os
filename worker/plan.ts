import { activeCardIdentityPredicate } from './card-identity'
import { Hono } from 'hono'
import type { Chapter, ExamBlueprint, FocusSession, Goal, Lesson, LessonStatus, Note, PlanStep, Resource, Today, TrackPath, Week, WeekRow } from '../shared/types'
import { newStudiedToday } from './srs'
import { type Env, DAY_MS, HttpError, clampInt, dayKey, dayStart, getSettings, optStr, parseJson, str, tzOffsetMs, uid } from './util'

export const planApi = new Hono<{ Bindings: Env }>()

async function body(c: { req: { json(): Promise<unknown> } }): Promise<Record<string, unknown>> {
  try {
    return (await c.req.json()) as Record<string, unknown>
  } catch {
    throw new HttpError(400, 'Dữ liệu gửi lên không phải JSON hợp lệ.')
  }
}

// ---------- Dates (learner's time zone) ----------
const isDay = (s: unknown): s is string => typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s)
/** UTC ms of local midnight for a YYYY-MM-DD day key. */
const dayToMs = (env: Env, day: string) => Date.parse(`${day}T00:00:00Z`) - tzOffsetMs(env)
const addDays = (day: string, n: number) => new Date(Date.parse(`${day}T00:00:00Z`) + n * DAY_MS).toISOString().slice(0, 10)
/** ISO weekday 1..7 of a day key. */
const weekday = (day: string) => ((new Date(`${day}T00:00:00Z`).getUTCDay() + 6) % 7) + 1
const mondayOf = (day: string) => addDays(day, 1 - weekday(day))

// ---------- Activity minutes per (day, track) ----------
interface Activity { day: string; track_id: string | null; minutes: number }

async function activity(env: Env, from: number, to: number): Promise<Activity[]> {
  const off = tzOffsetMs(env)
  const now = Date.now()
  const r = await env.DB.prepare(
    `SELECT day, track_id, sum(m) AS minutes FROM (
       SELECT strftime('%Y-%m-%d', (f.started_at + ?3) / 1000, 'unixepoch') AS day, f.track_id,
              min(f.planned_min + f.extra_min, (coalesce(f.ended_at, ?4) - f.started_at) / 60000.0) AS m
         FROM focus_sessions f WHERE f.started_at >= ?1 AND f.started_at < ?2
       UNION ALL
       SELECT strftime('%Y-%m-%d', (r.reviewed_at + ?3) / 1000, 'unixepoch'), d.track_id,
              min(coalesce(r.duration_ms, 10000), 120000) / 60000.0
         FROM review_log r JOIN cards c ON c.id = r.card_id JOIN decks d ON d.id = c.deck_id
         WHERE r.reviewed_at >= ?1 AND r.reviewed_at < ?2
       UNION ALL
       SELECT strftime('%Y-%m-%d', (e.started_at + ?3) / 1000, 'unixepoch'), e.track_id,
              min((e.submitted_at - e.started_at) / 60000.0, coalesce(e.time_limit_s / 60.0, 120))
         FROM exams e WHERE e.submitted_at IS NOT NULL AND e.started_at >= ?1 AND e.started_at < ?2
     ) GROUP BY day, track_id`,
  )
    .bind(from, to, off, now)
    .all<Activity>()
  return r.results
}

// ---------- Lessons ----------
interface LessonRow {
  id: string
  chapter_id: string
  track_id: string
  position: number
  title: string
  minutes: number
  guide: string
  resources: string
  deck_id: string | null
  domain: string | null
  status: LessonStatus | null
  mastered_at: number | null
  notes: number
  chapter_title: string
  chapter_position: number
}

const LESSON_SELECT = `SELECT l.*, lp.status, lp.mastered_at, ch.title AS chapter_title, ch.position AS chapter_position,
  (SELECT count(*) FROM notes n WHERE n.lesson_id = l.id) AS notes
  FROM lessons l JOIN chapters ch ON ch.id = l.chapter_id LEFT JOIN lesson_progress lp ON lp.lesson_id = l.id`

function toLesson(r: LessonRow): Lesson {
  const linked = r.guide.match(/\/learn\/([^\s)]+?)(?:[).,]|\s|$)/)?.[1] ?? null
  return {
    id: r.id,
    chapter_id: r.chapter_id,
    track_id: r.track_id,
    position: r.position,
    title: r.title,
    minutes: r.minutes,
    guide: r.guide,
    learn_id: linked,
    resources: parseJson<Resource[]>(r.resources, []),
    deck_id: r.deck_id,
    domain: r.domain,
    status: r.status ?? 'todo',
    mastered_at: r.mastered_at,
    notes: r.notes,
  }
}

async function lessonById(env: Env, id: string): Promise<LessonRow | null> {
  return env.DB.prepare(`${LESSON_SELECT} WHERE l.id = ?1`).bind(id).first<LessonRow>()
}

/** The lesson to work on next in a track: the first one in progress, else the first not yet started. */
async function nextLesson(env: Env, trackId: string): Promise<LessonRow | null> {
  return env.DB.prepare(
    `${LESSON_SELECT} WHERE l.track_id = ?1 AND coalesce(lp.status, 'todo') != 'mastered'
     ORDER BY coalesce(lp.status, 'todo') = 'learning' DESC, ch.position, l.position LIMIT 1`,
  )
    .bind(trackId)
    .first<LessonRow>()
}

async function setProgress(env: Env, lessonId: string, status: LessonStatus) {
  const now = Date.now()
  await env.DB.prepare(
    `INSERT INTO lesson_progress (lesson_id, status, started_at, mastered_at, updated_at) VALUES (?1, ?2, ?3, ?4, ?3)
     ON CONFLICT(lesson_id) DO UPDATE SET status = ?2, updated_at = ?3,
       started_at = coalesce(started_at, CASE WHEN ?2 != 'todo' THEN ?3 END),
       mastered_at = CASE WHEN ?2 = 'mastered' THEN ?3 ELSE NULL END
       WHERE lesson_progress.status IS NOT excluded.status`,
  )
    .bind(lessonId, status, now, status === 'mastered' ? now : null)
    .run()
}

// ---------- Goals ----------
async function goals(env: Env): Promise<Goal[]> {
  const today = dayKey(Date.now(), env)
  const r = await env.DB.prepare('SELECT id, track_id, title, target_date FROM goals ORDER BY target_date').all<Omit<Goal, 'days_left'>>()
  return r.results.map((g) => ({ ...g, days_left: Math.round((Date.parse(`${g.target_date}T00:00:00Z`) - Date.parse(`${today}T00:00:00Z`)) / DAY_MS) }))
}

planApi.get('/goals', async (c) => c.json(await goals(c.env)))
planApi.post('/goals', async (c) => {
  const b = await body(c)
  const title = str(b.title, 200)
  if (!title) throw new HttpError(400, 'Cần tên mục tiêu, ví dụ "Thi Databricks DE Associate".')
  if (!isDay(b.target_date)) throw new HttpError(400, 'Ngày thi cần dạng YYYY-MM-DD.')
  const id = uid('g')
  await c.env.DB.prepare('INSERT INTO goals (id, track_id, title, target_date, created_at) VALUES (?1, ?2, ?3, ?4, ?5)')
    .bind(id, optStr(b.track_id, 100), title, b.target_date, Date.now())
    .run()
  return c.json({ id })
})
planApi.delete('/goals/:id', async (c) => {
  await c.env.DB.prepare('DELETE FROM goals WHERE id = ?1').bind(c.req.param('id')).run()
  return c.json({ ok: true })
})

// ---------- Notes ----------
const NOTE_SELECT = `SELECT n.*, l.title AS lesson_title, t.name AS track_name FROM notes n
  LEFT JOIN lessons l ON l.id = n.lesson_id LEFT JOIN tracks t ON t.id = n.track_id`

async function noteById(env: Env, id: string): Promise<Note | null> {
  return env.DB.prepare(`${NOTE_SELECT} WHERE n.id = ?1`).bind(id).first<Note>()
}

planApi.get('/notes', async (c) => {
  const q = c.req.query()
  const r = await c.env.DB.prepare(
    `${NOTE_SELECT} WHERE (?1 IS NULL OR n.track_id = ?1) AND (?2 IS NULL OR n.lesson_id = ?2)
       AND (?3 IS NULL OR n.title LIKE ?3 OR n.body LIKE ?3)
     ORDER BY n.updated_at DESC LIMIT 200`,
  )
    .bind(q.track || null, q.lesson || null, q.q ? `%${q.q}%` : null)
    .all<Note>()
  return c.json(r.results)
})

planApi.get('/notes/:id', async (c) => {
  const n = await noteById(c.env, c.req.param('id'))
  if (!n) throw new HttpError(404, 'Không tìm thấy ghi chú')
  return c.json(n)
})

planApi.post('/notes', async (c) => {
  const b = await body(c)
  const id = uid('n')
  const now = Date.now()
  let trackId = optStr(b.track_id, 100)
  const lessonId = optStr(b.lesson_id, 100)
  if (lessonId && !trackId) trackId = (await lessonById(c.env, lessonId))?.track_id ?? null
  await c.env.DB.prepare(
    'INSERT INTO notes (id, track_id, lesson_id, session_id, kind, title, body, created_at, updated_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?8)',
  )
    .bind(id, trackId, lessonId, optStr(b.session_id, 100), b.kind === 'quick' ? 'quick' : 'long', str(b.title, 300), str(b.body, 200_000), now)
    .run()
  return c.json(await noteById(c.env, id))
})

planApi.put('/notes/:id', async (c) => {
  const b = await body(c)
  const r = await c.env.DB.prepare(
    `UPDATE notes SET title = coalesce(?2, title), body = coalesce(?3, body), kind = coalesce(?4, kind),
       lesson_id = CASE WHEN ?5 THEN ?6 ELSE lesson_id END, track_id = coalesce(?7, track_id), updated_at = ?8 WHERE id = ?1`,
  )
    .bind(
      c.req.param('id'),
      typeof b.title === 'string' ? b.title.slice(0, 300) : null,
      typeof b.body === 'string' ? b.body.slice(0, 200_000) : null,
      b.kind === 'quick' || b.kind === 'long' ? b.kind : null,
      'lesson_id' in b ? 1 : 0,
      optStr(b.lesson_id, 100),
      optStr(b.track_id, 100),
      Date.now(),
    )
    .run()
  if (!r.meta.changes) throw new HttpError(404, 'Không tìm thấy ghi chú')
  return c.json(await noteById(c.env, c.req.param('id')))
})

planApi.delete('/notes/:id', async (c) => {
  await c.env.DB.prepare('DELETE FROM notes WHERE id = ?1').bind(c.req.param('id')).run()
  return c.json({ ok: true })
})

// ---------- Learning path ----------
planApi.get('/tracks/:id/path', async (c) => {
  const env = c.env
  const t = await env.DB.prepare('SELECT * FROM tracks WHERE id = ?1').bind(c.req.param('id')).first<{
    id: string; kind: 'language' | 'tech' | 'cert'; name: string; description: string; lang: string | null; exam: string | null
  }>()
  if (!t) throw new HttpError(404, 'Không tìm thấy track')
  const chapters = await env.DB.prepare('SELECT id, position, title FROM chapters WHERE track_id = ?1 ORDER BY position').bind(t.id).all<Omit<Chapter, 'lessons'>>()
  const lessons = await env.DB.prepare(`${LESSON_SELECT} WHERE l.track_id = ?1 ORDER BY ch.position, l.position`).bind(t.id).all<LessonRow>()
  const byChapter = new Map<string, Lesson[]>()
  for (const l of lessons.results) {
    if (!byChapter.has(l.chapter_id)) byChapter.set(l.chapter_id, [])
    byChapter.get(l.chapter_id)!.push(toLesson(l))
  }
  const out: TrackPath = {
    track: { ...t, exam: parseJson<ExamBlueprint | null>(t.exam, null) },
    chapters: chapters.results.map((ch) => ({ ...ch, lessons: byChapter.get(ch.id) ?? [] })),
    current_lesson_id: (await nextLesson(env, t.id))?.id ?? null,
  }
  return c.json(out)
})

planApi.get('/lessons/:id', async (c) => {
  const l = await lessonById(c.env, c.req.param('id'))
  if (!l) throw new HttpError(404, 'Không tìm thấy bài')
  return c.json({ ...toLesson(l), chapter_title: l.chapter_title, chapter_position: l.chapter_position })
})

planApi.put('/lessons/:id/progress', async (c) => {
  const b = await body(c)
  const status = b.status as LessonStatus
  if (!['todo', 'learning', 'mastered'].includes(status)) throw new HttpError(400, 'status phải là todo, learning hoặc mastered')
  if (!(await lessonById(c.env, c.req.param('id')))) throw new HttpError(404, 'Không tìm thấy bài')
  await setProgress(c.env, c.req.param('id'), status)
  return c.json({ ok: true })
})

// ---------- Focus sessions ----------
interface SessionRow {
  id: string
  track_id: string | null
  lesson_id: string | null
  planned_min: number
  extra_min: number
  started_at: number
  ended_at: number | null
  ended_early: number
}

async function sessionView(env: Env, id: string): Promise<FocusSession> {
  const s = await env.DB.prepare('SELECT * FROM focus_sessions WHERE id = ?1').bind(id).first<SessionRow>()
  if (!s) throw new HttpError(404, 'Không tìm thấy phiên học')
  const l = s.lesson_id ? await lessonById(env, s.lesson_id) : null
  const track = s.track_id ? await env.DB.prepare('SELECT name FROM tracks WHERE id = ?1').bind(s.track_id).first<{ name: string }>() : null
  const note = await env.DB.prepare(`${NOTE_SELECT} WHERE n.session_id = ?1 ORDER BY n.created_at LIMIT 1`).bind(id).first<Note>()
  return {
    ...s,
    ended_early: !!s.ended_early,
    server_now: Date.now(),
    lesson: l ? toLesson(l) : null,
    track_name: track?.name ?? null,
    chapter_title: l ? l.chapter_title : null,
    note: note ?? null,
  }
}

planApi.post('/focus', async (c) => {
  const env = c.env
  const b = await body(c)
  const settings = await getSettings(env)
  const lesson = typeof b.lesson_id === 'string' ? await lessonById(env, b.lesson_id) : null
  if (b.lesson_id && !lesson) throw new HttpError(404, 'Không tìm thấy bài')
  const trackId = lesson?.track_id ?? optStr(b.track_id, 100)
  const now = Date.now()
  const id = uid('f')
  await env.DB.batch([
    // Only one session at a time: close any that is still open.
    env.DB.prepare('UPDATE focus_sessions SET ended_at = ?1, ended_early = 1 WHERE ended_at IS NULL').bind(now),
    env.DB.prepare('INSERT INTO focus_sessions (id, track_id, lesson_id, planned_min, started_at) VALUES (?1, ?2, ?3, ?4, ?5)').bind(
      id,
      trackId,
      lesson?.id ?? null,
      clampInt(b.minutes, 5, 180, settings.session_minutes),
      now,
    ),
  ])
  if (lesson && (lesson.status ?? 'todo') === 'todo') await setProgress(env, lesson.id, 'learning')
  return c.json(await sessionView(env, id))
})

planApi.get('/focus/:id', async (c) => c.json(await sessionView(c.env, c.req.param('id'))))

planApi.post('/focus/:id/extend', async (c) => {
  const b = await body(c)
  const r = await c.env.DB.prepare('UPDATE focus_sessions SET extra_min = min(extra_min + ?2, 120) WHERE id = ?1 AND ended_at IS NULL')
    .bind(c.req.param('id'), clampInt(b.minutes, 1, 60, 10))
    .run()
  if (!r.meta.changes) throw new HttpError(409, 'Phiên học này đã kết thúc. Bắt đầu một phiên mới.')
  return c.json(await sessionView(c.env, c.req.param('id')))
})

planApi.post('/focus/:id/end', async (c) => {
  const env = c.env
  const b = await body(c)
  const s = await env.DB.prepare('SELECT * FROM focus_sessions WHERE id = ?1').bind(c.req.param('id')).first<SessionRow>()
  if (!s) throw new HttpError(404, 'Không tìm thấy phiên học')
  if (s.ended_at == null) {
    const now = Date.now()
    const early = now < s.started_at + (s.planned_min + s.extra_min) * 60_000 - 30_000
    await env.DB.prepare('UPDATE focus_sessions SET ended_at = ?2, ended_early = ?3 WHERE id = ?1').bind(s.id, now, early ? 1 : 0).run()
  }
  if (b.mastered === true && s.lesson_id) await setProgress(env, s.lesson_id, 'mastered')
  return c.json(await sessionView(env, s.id))
})

// ---------- Today: the app builds tonight's plan ----------
planApi.get('/today', async (c) => {
  const env = c.env
  const now = Date.now()
  const today = dayKey(now, env)
  const settings = await getSettings(env)

  const tracks = await env.DB.prepare('SELECT id, name, kind, exam FROM tracks ORDER BY created_at').all<{ id: string; name: string; kind: string; exam: string | null }>()
  const trackName = new Map(tracks.results.map((t) => [t.id, t.name]))
  const allGoals = await goals(env)
  const goal = allGoals.find((g) => g.days_left >= 0) ?? null
  const plan: PlanStep[] = []

  // 1. Review: due cards + today's remaining new cards.
  const due = await env.DB.prepare(
    `SELECT d.track_id, count(*) AS n FROM card_state cs JOIN cards c ON c.id = cs.card_id JOIN decks d ON d.id = c.deck_id
     WHERE c.suspended = 0 AND ${activeCardIdentityPredicate} AND cs.due <= ?1 GROUP BY d.track_id ORDER BY n DESC`,
  )
    .bind(now)
    .all<{ track_id: string; n: number }>()
  const newAvail = await env.DB.prepare(
    `SELECT count(*) AS n FROM cards c LEFT JOIN card_state cs ON cs.card_id = c.id WHERE c.suspended = 0 AND ${activeCardIdentityPredicate} AND cs.card_id IS NULL`,
  ).first<{ n: number }>()
  const newCards = Math.min(newAvail?.n ?? 0, Math.max(0, settings.new_per_day - (await newStudiedToday(env))))
  const dueTotal = due.results.reduce((a, r) => a + r.n, 0)
  if (dueTotal + newCards > 0) {
    const avg = await env.DB.prepare(
      'SELECT avg(duration_ms) AS ms FROM review_log WHERE reviewed_at >= ?1 AND duration_ms BETWEEN 1000 AND 120000',
    )
      .bind(now - 30 * DAY_MS)
      .first<{ ms: number | null }>()
    const sec = (avg?.ms ?? 12_000) / 1000
    plan.push({
      kind: 'review',
      // New cards take roughly twice as long: first exposure plus a learning step.
      minutes: Math.max(1, Math.ceil(((dueTotal + newCards * 2) * sec) / 60)),
      due: dueTotal,
      new_cards: newCards,
      by_track: due.results.map((r) => ({ track_id: r.track_id, name: trackName.get(r.track_id) ?? r.track_id, count: r.n })),
    })
  }

  // 2. Next lesson: track with the nearest exam first, then the track studied least recently.
  const lastStudied = await env.DB.prepare('SELECT track_id, max(started_at) AS t FROM focus_sessions WHERE track_id IS NOT NULL GROUP BY track_id').all<{ track_id: string; t: number }>()
  const last = new Map(lastStudied.results.map((r) => [r.track_id, r.t]))
  const goalRank = new Map<string, number>()
  allGoals.filter((g) => g.days_left >= 0 && g.track_id).forEach((g, i) => goalRank.has(g.track_id!) || goalRank.set(g.track_id!, i))
  const ordered = tracks.results
    .map((t) => t.id)
    .sort((a, b) => (goalRank.get(a) ?? 99) - (goalRank.get(b) ?? 99) || (last.get(a) ?? 0) - (last.get(b) ?? 0))
  let lessonTrack: string | null = null
  for (const tid of ordered) {
    const l = await nextLesson(env, tid)
    if (!l) continue
    lessonTrack = tid
    plan.push({
      kind: 'lesson',
      minutes: settings.session_minutes,
      lesson: toLesson(l),
      track_name: trackName.get(tid) ?? tid,
      chapter_title: l.chapter_title,
      chapter_position: l.chapter_position,
    })
    break
  }

  // 3. Short test on the weakest domain, unless that track was already tested today.
  const testedToday = new Set(
    (await env.DB.prepare('SELECT DISTINCT track_id FROM exams WHERE submitted_at >= ?1').bind(dayStart(env)).all<{ track_id: string }>()).results.map((r) => r.track_id),
  )
  const qCount = new Map(
    (await env.DB.prepare('SELECT track_id, count(*) AS n FROM questions WHERE active = 1 GROUP BY track_id').all<{ track_id: string; n: number }>()).results.map((r) => [r.track_id, r.n]),
  )
  const testCandidates = [goal?.track_id, lessonTrack, ...ordered].filter((t): t is string => !!t && (qCount.get(t) ?? 0) > 0 && !testedToday.has(t))
  const testTrack = testCandidates[0]
  if (testTrack) {
    const stats = await env.DB.prepare(
      `SELECT q.domain, count(DISTINCT q.id) AS questions, count(ea.question_id) AS attempts, coalesce(sum(ea.correct), 0) AS correct
       FROM questions q LEFT JOIN exam_answers ea ON ea.question_id = q.id AND ea.correct IS NOT NULL
       WHERE q.track_id = ?1 AND q.active = 1 AND q.type != 'essay' GROUP BY q.domain`,
    )
      .bind(testTrack)
      .all<{ domain: string; questions: number; attempts: number; correct: number }>()
    // Laplace-smoothed accuracy: untried domains count as 50%.
    const weakest = stats.results.sort((a, b) => (a.correct + 1) / (a.attempts + 2) - (b.correct + 1) / (b.attempts + 2))[0]
    if (weakest) {
      const blueprint = parseJson<ExamBlueprint | null>(tracks.results.find((t) => t.id === testTrack)?.exam, null)
      const lastExam = await env.DB.prepare(
        `SELECT ea.exam_id, count(*) AS total, coalesce(sum(ea.correct), 0) AS correct
         FROM exam_answers ea JOIN questions q ON q.id = ea.question_id
         WHERE q.track_id = ?1 AND q.domain = ?2 AND ea.correct IS NOT NULL
         GROUP BY ea.exam_id ORDER BY max(ea.answered_at) DESC LIMIT 1`,
      )
        .bind(testTrack, weakest.domain)
        .first<{ total: number; correct: number }>()
      const count = Math.min(10, weakest.questions)
      plan.push({
        kind: 'test',
        minutes: Math.max(3, Math.round(count * 0.8)),
        track_id: testTrack,
        track_name: trackName.get(testTrack) ?? testTrack,
        domain: weakest.domain,
        domain_name: blueprint?.domains.find((d) => d.id === weakest.domain)?.name ?? weakest.domain,
        count,
        last: lastExam ? { correct: lastExam.correct, total: lastExam.total } : null,
      })
    }
  }

  // Unfinished thought: the latest note touched in the last 3 days.
  const openNote = await env.DB.prepare(`${NOTE_SELECT} WHERE n.updated_at >= ?1 ORDER BY n.updated_at DESC LIMIT 1`)
    .bind(now - 3 * DAY_MS)
    .first<Note>()

  const active = await env.DB.prepare(
    `SELECT f.id, f.started_at, f.planned_min, f.extra_min, l.title AS lesson_title FROM focus_sessions f
     LEFT JOIN lessons l ON l.id = f.lesson_id WHERE f.ended_at IS NULL ORDER BY f.started_at DESC LIMIT 1`,
  ).first<{ id: string; started_at: number; planned_min: number; extra_min: number; lesson_title: string | null }>()
  const activeEnds = active ? active.started_at + (active.planned_min + active.extra_min) * 60_000 : 0

  const monday = mondayOf(today)
  const week = await activity(env, dayToMs(env, monday), dayToMs(env, addDays(monday, 7)))
  const activeDays = new Set(week.filter((a) => a.minutes >= 1).map((a) => a.day))

  const out: Today = {
    date: today,
    weekday: weekday(today),
    minutes: plan.reduce((a, p) => a + p.minutes, 0),
    plan,
    open_note: openNote ?? null,
    // A session left open long after its end is treated as abandoned.
    active_session: active && now < activeEnds + 30 * 60_000 ? { id: active.id, lesson_title: active.lesson_title, ends_at: activeEnds } : null,
    goal,
    week: { days: activeDays.size, minutes: Math.round(week.reduce((a, w) => a + w.minutes, 0)) },
    today_minutes: Math.round(week.filter((a) => a.day === today).reduce((a, w) => a + w.minutes, 0)),
    session_minutes: settings.session_minutes,
    has_content: tracks.results.length > 0,
  }
  return c.json(out)
})

// ---------- Weekly review ----------
async function weekPerformance(env: Env, from: number, to: number) {
  const questions = await env.DB.prepare(`SELECT count(*) AS attempted, coalesce(sum(a.correct),0) AS correct
    FROM exam_answers a JOIN exams e ON e.id = a.exam_id JOIN questions q ON q.id = a.question_id
    WHERE e.submitted_at >= ?1 AND e.submitted_at < ?2 AND a.correct IS NOT NULL AND q.type IN ('single','multi','text')`)
    .bind(from, to).first<{ attempted: number; correct: number }>()
  const reviews = await env.DB.prepare(`SELECT coalesce(sum(CASE WHEN rating >= 3 THEN 1 ELSE 0 END),0) AS review_passes,
    coalesce(sum(CASE WHEN rating <= 2 THEN 1 ELSE 0 END),0) AS review_lapses
    FROM review_log WHERE reviewed_at >= ?1 AND reviewed_at < ?2`)
    .bind(from, to).first<{ review_passes: number; review_lapses: number }>()
  return { attempted: questions?.attempted ?? 0, correct: questions?.correct ?? 0, review_passes: reviews?.review_passes ?? 0, review_lapses: reviews?.review_lapses ?? 0 }
}

planApi.get('/week', async (c) => {
  const env = c.env
  const today = dayKey(Date.now(), env)
  const start = mondayOf(isDay(c.req.query('start')) ? c.req.query('start')! : today)
  const end = addDays(start, 6)
  const from = dayToMs(env, start)
  const to = dayToMs(env, addDays(start, 7))
  const acts = await activity(env, from, to)
  const tracks = await env.DB.prepare('SELECT id, name FROM tracks ORDER BY created_at').all<{ id: string; name: string }>()
  const rows: WeekRow[] = tracks.results.map((t) => ({ track_id: t.id, name: t.name, minutes: Array(7).fill(0) as number[] }))
  const byId = new Map(rows.map((r) => [r.track_id, r]))
  for (const a of acts) {
    const row = a.track_id ? byId.get(a.track_id) : undefined
    const i = Math.round((Date.parse(`${a.day}T00:00:00Z`) - Date.parse(`${start}T00:00:00Z`)) / DAY_MS)
    if (row && i >= 0 && i < 7) row.minutes[i] += a.minutes
  }
  for (const r of rows) r.minutes = r.minutes.map((m) => Math.round(m))
  const counts = await env.DB.prepare(
    `SELECT (SELECT count(*) FROM review_log WHERE reviewed_at >= ?1 AND reviewed_at < ?2) AS cards,
            (SELECT count(*) FROM lesson_progress WHERE mastered_at >= ?1 AND mastered_at < ?2) AS lessons_mastered,
            (SELECT count(*) FROM exam_answers WHERE answered_at >= ?1 AND answered_at < ?2 AND correct IS NOT NULL) AS answers`,
  )
    .bind(from, to)
    .first<{ cards: number; lessons_mastered: number; answers: number }>()
  const refl = await env.DB.prepare('SELECT answers, updated_at FROM weekly_reflections WHERE week_start = ?1').bind(start).first<{ answers: string; updated_at: number }>()
  const practice = await env.DB.prepare('SELECT count(*) AS n FROM practice_attempts WHERE created_at >= ?1 AND created_at < ?2').bind(from, to).first<{ n: number }>()
  const performance = {
    current: await weekPerformance(env, from, to),
    previous: await weekPerformance(env, from - 7 * DAY_MS, from),
  }
  const nextStart = addDays(start, 7)
  const out: Week = {
    week_start: start,
    week_end: end,
    prev: addDays(start, -7),
    next: nextStart <= today ? nextStart : null,
    rows: rows.filter((r) => r.minutes.some((m) => m > 0)),
    practice_attempts: practice?.n ?? 0,
    totals: {
      minutes: Math.round(acts.reduce((a, x) => a + x.minutes, 0)),
      days: new Set(acts.filter((a) => a.minutes >= 1).map((a) => a.day)).size,
      cards: counts?.cards ?? 0,
      lessons_mastered: counts?.lessons_mastered ?? 0,
      answers: counts?.answers ?? 0,
    },
    performance,
    answers: parseJson(refl?.answers, {}),
    updated_at: refl?.updated_at ?? null,
  }
  return c.json(out)
})

planApi.put('/week/:start', async (c) => {
  const start = c.req.param('start')
  if (!isDay(start) || weekday(start) !== 1) throw new HttpError(400, 'Tuần phải bắt đầu bằng ngày thứ Hai, dạng YYYY-MM-DD.')
  const b = await body(c)
  const a = (b.answers ?? {}) as Record<string, unknown>
  const answers = { fast: str(a.fast, 5000), stuck: str(a.stuck, 5000), next: str(a.next, 5000) }
  await c.env.DB.prepare(
    'INSERT INTO weekly_reflections (week_start, answers, updated_at) VALUES (?1, ?2, ?3) ON CONFLICT(week_start) DO UPDATE SET answers = ?2, updated_at = ?3 WHERE weekly_reflections.answers IS NOT excluded.answers',
  )
    .bind(start, JSON.stringify(answers), Date.now())
    .run()
  return c.json({ ok: true })
})
