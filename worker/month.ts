import { activeCardIdentityPredicate } from './card-identity'
import { assessmentScopes } from './assessment'
import { Hono } from 'hono'
import type { MonthMetric, MonthPlan, MonthReport, MonthTargets } from '../shared/types'
import { DAY_MS, type Env, HttpError, dayStart, parseJson, tzOffsetMs } from './util'

export const monthApi = new Hono<{ Bindings: Env }>()

const KEY = (id: string) => `month_start:${id}`

const LABELS: Record<keyof MonthTargets, [string, string]> = {
  words: ['Từ/thẻ đã học', 'từ'],
  mastered: ['Từ đã thuộc chắc', 'từ'],
  lessons: ['Bài học từng bước', 'bài'],
  quiz_pct: ['Điểm bài ngắn (TB)', '%'],
  mock_pct: ['Điểm thi thử (cao nhất)', '%'],
  active_days: ['Ngày có học', 'ngày'],
}

async function report(env: Env, id: string, requestedStage?: string): Promise<MonthReport> {
  const track = await env.DB.prepare('SELECT id, name FROM tracks WHERE id = ?1').bind(id).first<{ id: string; name: string }>()
  if (!track) throw new HttpError(404, 'Không tìm thấy khoá học.')
  const planRow = await env.DB.prepare('SELECT data FROM track_plans WHERE track_id = ?1').bind(id).first<{ data: string }>()
  const plan = planRow ? parseJson<MonthPlan | null>(planRow.data, null) : null
  const availableStages = [...new Set(assessmentScopes.filter(s => s.track_id === id && !s.optional).map(s => s.stage))].sort()
  const stage = requestedStage || availableStages[0] || null
  if (requestedStage && !availableStages.includes(requestedStage)) throw new HttpError(400, 'Chưa có phạm vi kiểm tra cho bậc này.')
  const off = tzOffsetMs(env)

  // Day 1 is the day the learner pressed "Bắt đầu"; without that, the day of the first study activity.
  const set = await env.DB.prepare('SELECT value FROM settings WHERE key = ?1').bind(KEY(id)).first<{ value: string }>()
  let start: number | null = set ? Number(set.value) || null : null
  const explicit = start != null
  if (start == null) {
    const first = await env.DB.prepare(
      `SELECT MIN(t) AS t FROM (
         SELECT MIN(rl.reviewed_at) AS t FROM review_log rl JOIN cards c ON c.id = rl.card_id JOIN decks d ON d.id = c.deck_id WHERE d.track_id = ?1
         UNION ALL SELECT MIN(p.updated_at) FROM learn_progress p JOIN learn_lessons l ON l.id = p.lesson_id WHERE l.track_id = ?1
         UNION ALL SELECT MIN(submitted_at) FROM exams WHERE track_id = ?1 AND submitted_at IS NOT NULL)`,
    )
      .bind(id)
      .first<{ t: number | null }>()
    start = first?.t ? dayStart(env, first.t) : null
  }
  const now = Date.now()
  const since = start ?? now
  const day = start == null ? 0 : Math.max(1, Math.floor((dayStart(env, now) - dayStart(env, start)) / DAY_MS) + 1)

  const [words, mastered, lessonRows, quiz, mocks, activeRows, today, lessonList, deckRows] = await Promise.all([
    env.DB.prepare(
      `SELECT COUNT(DISTINCT rl.card_id) AS n FROM review_log rl JOIN cards c ON c.id = rl.card_id JOIN decks d ON d.id = c.deck_id WHERE d.track_id = ?1 AND rl.reviewed_at >= ?2`,
    )
      .bind(id, since)
      .first<{ n: number }>(),
    env.DB.prepare(
      `SELECT COUNT(*) AS n FROM card_state s JOIN cards c ON c.id = s.card_id JOIN decks d ON d.id = c.deck_id
       WHERE d.track_id = ?1 AND s.state = 2 AND COALESCE(json_extract(s.fsrs, '$.stability'), 0) >= 7
         AND s.card_id IN (SELECT card_id FROM review_log WHERE reviewed_at >= ?2)`,
    )
      .bind(id, since)
      .first<{ n: number }>(),
    env.DB.prepare(`SELECT l.slug FROM learn_progress p JOIN learn_lessons l ON l.id = p.lesson_id WHERE l.track_id = ?1 AND p.done = 1 AND p.updated_at >= ?2`)
      .bind(id, since)
      .all<{ slug: string }>(),
    env.DB.prepare(`SELECT AVG(100.0 * score / max_score) AS pct FROM exams WHERE track_id = ?1 AND mode = 'short' AND submitted_at >= ?2 AND max_score > 0 AND (?3 IS NULL OR json_extract(scope_json,'$.stage')=?3)`)
      .bind(id, since, stage)
      .first<{ pct: number | null }>(),
    env.DB.prepare(`SELECT 100.0 * score / max_score AS pct FROM exams WHERE track_id = ?1 AND mode = 'long' AND submitted_at >= ?2 AND max_score > 0 AND (?3 IS NULL OR json_extract(scope_json,'$.stage')=?3) ORDER BY submitted_at`)
      .bind(id, since, stage)
      .all<{ pct: number }>(),
    env.DB.prepare(
      `SELECT DISTINCT d FROM (
         SELECT CAST((rl.reviewed_at + ?3) / 86400000 AS INTEGER) AS d FROM review_log rl JOIN cards c ON c.id = rl.card_id JOIN decks k ON k.id = c.deck_id WHERE k.track_id = ?1 AND rl.reviewed_at >= ?2
         UNION SELECT CAST((p.updated_at + ?3) / 86400000 AS INTEGER) FROM learn_progress p JOIN learn_lessons l ON l.id = p.lesson_id WHERE l.track_id = ?1 AND p.updated_at >= ?2
         UNION SELECT CAST((submitted_at + ?3) / 86400000 AS INTEGER) FROM exams WHERE track_id = ?1 AND submitted_at >= ?2)`,
    )
      .bind(id, since, off)
      .all<{ d: number }>(),
    env.DB.prepare(`SELECT COUNT(DISTINCT rl.card_id) AS n FROM review_log rl JOIN cards c ON c.id = rl.card_id JOIN decks d ON d.id = c.deck_id WHERE d.track_id = ?1 AND rl.reviewed_at >= ?2`)
      .bind(id, dayStart(env))
      .first<{ n: number }>(),
    env.DB.prepare(`SELECT l.slug, l.title, COALESCE(p.done, 0) AS done FROM learn_lessons l LEFT JOIN learn_progress p ON p.lesson_id = l.id WHERE l.track_id = ?1 ORDER BY l.position, l.title`)
      .bind(id)
      .all<{ slug: string; title: string; done: number }>(),
    env.DB.prepare(
      `SELECT d.id, d.name, COUNT(c.id) AS cards,
              COUNT(DISTINCT CASE WHEN c.id IN (SELECT card_id FROM review_log WHERE reviewed_at >= ?2) THEN c.id END) AS seen
       FROM decks d LEFT JOIN cards c ON c.deck_id = d.id AND c.suspended = 0 AND ${activeCardIdentityPredicate} WHERE d.track_id = ?1 GROUP BY d.id ORDER BY d.created_at`,
    )
      .bind(id, since)
      .all<{ id: string; name: string; cards: number; seen: number }>(),
  ])

  const mockPct = mocks.results.map((r) => Math.round(r.pct))
  const mockSince = mockPct // current month and selected assessment stage only
  const actual: Record<keyof MonthTargets, number | null> = {
    words: words?.n ?? 0,
    mastered: mastered?.n ?? 0,
    lessons: lessonRows.results.length,
    quiz_pct: quiz?.pct == null ? null : Math.round(quiz.pct),
    mock_pct: mockPct.length ? Math.max(...mockPct) : null,
    active_days: activeRows.results.length,
  }
  const targets = plan?.targets
  const metrics: MonthMetric[] = targets
    ? (Object.keys(LABELS) as (keyof MonthTargets)[]).map((key) => ({
        key,
        label: LABELS[key][0],
        unit: LABELS[key][1],
        actual: actual[key],
        target: targets[key],
        ratio: targets[key] > 0 ? Math.min(1, (actual[key] ?? 0) / targets[key]) : 0,
      }))
    : []
  const overall = metrics.length ? metrics.reduce((a, m) => a + m.ratio, 0) / metrics.length : 0
  // "On track" compares the overall score with how much of the month has passed.
  const elapsed = Math.min(1, day / 30)
  const verdict: MonthReport['verdict'] = start == null ? 'not_started' : overall >= 0.9 ? 'done' : overall >= elapsed * 0.85 ? 'on_track' : 'behind'
  const startDay = start == null ? 0 : Math.floor((start + off) / DAY_MS)

  return {
    assessment_stage: stage,
    available_stages: availableStages,
    track_id: id,
    track_name: track.name,
    plan,
    start,
    explicit_start: explicit,
    day,
    days_left: start == null ? 30 : Math.max(0, 30 - day),
    metrics,
    overall,
    verdict,
    active: activeRows.results.map((r) => r.d - startDay).filter((n) => n >= 0 && n < 60).sort((a, b) => a - b),
    mock: { count: mockPct.length, first: mockPct[0] ?? null, latest: mockSince.at(-1) ?? null, best: mockPct.length ? Math.max(...mockPct) : null },
    words_today: today?.n ?? 0,
    lessons_done: lessonRows.results.map((r) => r.slug),
    lessons: lessonList.results.map((r) => ({ slug: r.slug, title: r.title, done: !!r.done })),
    decks: deckRows.results,
  }
}

monthApi.get('/tracks/:id/month', async (c) => c.json(await report(c.env, c.req.param('id'), c.req.query('stage'))))

/** Day 1 = today. Restarting resets the counters (everything is measured from the start date). */
monthApi.post('/tracks/:id/month/start', async (c) => {
  const id = c.req.param('id')
  const ok = await c.env.DB.prepare('SELECT 1 AS x FROM tracks WHERE id = ?1').bind(id).first()
  if (!ok) throw new HttpError(404, 'Không tìm thấy khoá học.')
  await c.env.DB.prepare('INSERT INTO settings (key, value) VALUES (?1, ?2) ON CONFLICT(key) DO UPDATE SET value = ?2').bind(KEY(id), String(dayStart(c.env))).run()
  return c.json(await report(c.env, id, c.req.query('stage')))
})
