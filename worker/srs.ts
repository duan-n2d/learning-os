import { DECK_ORDER_JOIN, assertCardNotRetired, activeCardIdentityPredicate } from './card-identity'
import { cleanExtra } from './card-extra'
import { DefaultScheduler, Rating } from 'ts-fsrs'
import type { ReviewCard } from '../shared/types'
import { type Env, HttpError, dayStart, getSettings, parseJson } from './util'

const makeScheduler = (retention: number) => DefaultScheduler({ version: 'FSRS-7', desiredRetention: retention, enableFuzz: true, learningSteps: ['1m', '10m'], relearningSteps: ['10m'] })
type Scheduler = Awaited<ReturnType<typeof makeScheduler>>
type FsrsCard = ReturnType<Scheduler['review']>['card']

const schedulers = new Map<number, Promise<Scheduler>>()

function scheduler(retention: number): Promise<Scheduler> {
  let s = schedulers.get(retention)
  if (!s) {
    s = makeScheduler(retention)
    schedulers.set(retention, s)
  }
  return s
}

/** Restore Date fields lost in JSON storage. */
function hydrate(json: string): FsrsCard {
  const raw = parseJson<Record<string, unknown>>(json, {})
  for (const k of ['dueAt', 'lastReviewAt']) {
    if (typeof raw[k] === 'string' || typeof raw[k] === 'number') raw[k] = new Date(raw[k] as string)
  }
  return raw as unknown as FsrsCard
}

const GRADES = [Rating.Again, Rating.Hard, Rating.Good, Rating.Easy] as const

function previewOf(s: Scheduler, card: FsrsCard, now: Date): Record<1 | 2 | 3 | 4, number> {
  const out = { 1: 0, 2: 0, 3: 0, 4: 0 } as Record<1 | 2 | 3 | 4, number>
  for (const p of s.preview({ card, now })) {
    out[p.grade as 1 | 2 | 3 | 4] = p.card.dueAt.getTime()
  }
  return out
}

interface QueueRow {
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
  track_id: string
  track_name: string
  lang: string | null
  fsrs: string | null
  due: number | null
  state: number | null
  extra: string | null
}

const CARD_COLS = `c.id, c.deck_id, c.front, c.back, c.reading, c.han_viet, c.example, c.tags, c.source, c.suspended, c.extra,
  d.track_id, t.name AS track_name, t.lang`

export async function newStudiedToday(env: Env): Promise<number> {
  const r = await env.DB.prepare('SELECT count(*) AS n FROM review_log WHERE prev_state = 0 AND reviewed_at >= ?1')
    .bind(dayStart(env))
    .first<{ n: number }>()
  return r?.n ?? 0
}

export async function buildQueue(env: Env, opts: { track?: string; deck?: string; limit: number; extraNew?: number }): Promise<{
  cards: ReviewCard[]
  due_total: number
  new_left: number
}> {
  const now = Date.now()
  const settings = await getSettings(env)
  const filter = opts.deck ? 'AND c.deck_id = ?2' : opts.track ? 'AND d.track_id = ?2' : 'AND ?2 IS NULL'
  const filterVal = opts.deck ?? opts.track ?? null

  const dueRows = await env.DB.prepare(
    `SELECT ${CARD_COLS}, cs.fsrs, cs.due, cs.state
     FROM cards c JOIN decks d ON d.id = c.deck_id JOIN tracks t ON t.id = d.track_id
     JOIN card_state cs ON cs.card_id = c.id
     WHERE c.suspended = 0 AND ${activeCardIdentityPredicate} AND cs.due <= ?1 ${filter}
     ORDER BY cs.due LIMIT ?3`,
  )
    .bind(now, filterVal, opts.limit)
    .all<QueueRow>()

  const dueTotal = await env.DB.prepare(
    `SELECT count(*) AS n FROM cards c JOIN decks d ON d.id = c.deck_id JOIN card_state cs ON cs.card_id = c.id
     WHERE c.suspended = 0 AND ${activeCardIdentityPredicate} AND cs.due <= ?1 ${filter}`,
  )
    .bind(now, filterVal)
    .first<{ n: number }>()

  const newLeft = Math.max(0, settings.new_per_day - (await newStudiedToday(env))) + (opts.extraNew ?? 0)
  let newRows: QueueRow[] = []
  if (newLeft > 0) {
    // Interleave new cards across tracks; mistake cards first.
    const r = await env.DB.prepare(
      `SELECT * FROM (
         SELECT ${CARD_COLS}, NULL AS fsrs, NULL AS due, NULL AS state,
           ROW_NUMBER() OVER (PARTITION BY d.track_id ORDER BY (c.source = 'mistake') DESC, o.pos IS NULL, o.pos, d.created_at, d.id, c.position, c.created_at) AS rn,
           (c.source = 'mistake') AS is_mistake
         FROM cards c JOIN decks d ON d.id = c.deck_id JOIN tracks t ON t.id = d.track_id
         ${DECK_ORDER_JOIN}
         LEFT JOIN card_state cs ON cs.card_id = c.id
         WHERE c.suspended = 0 AND ${activeCardIdentityPredicate} AND cs.card_id IS NULL AND ?1 >= 0 ${filter}
       ) ORDER BY is_mistake DESC, rn, track_id LIMIT ?3`,
    )
      .bind(now, filterVal, newLeft)
      .all<QueueRow>()
    newRows = r.results
  }

  // Mix: one new card after every 4 due cards.
  const merged: QueueRow[] = []
  const due = dueRows.results.slice()
  const fresh = newRows.slice()
  while (due.length || fresh.length) {
    for (let i = 0; i < 4 && due.length; i++) merged.push(due.shift()!)
    if (fresh.length) merged.push(fresh.shift()!)
  }

  const s = await scheduler(settings.desired_retention)
  const nowDate = new Date(now)
  const cards = merged.map((r): ReviewCard => {
    const card = r.fsrs ? hydrate(r.fsrs) : (s.newCard({ now: nowDate }) as FsrsCard)
    return {
      id: r.id,
      deck_id: r.deck_id,
      front: r.front,
      back: r.back,
      reading: r.reading,
      han_viet: r.han_viet,
      example: r.example,
      tags: parseJson<string[]>(r.tags, []),
      source: r.source,
      suspended: !!r.suspended,
      due: r.due,
      state: r.state,
      track_id: r.track_id,
      track_name: r.track_name,
      lang: r.lang,
      extra: cleanExtra(parseJson<unknown>(r.extra, null)),
      preview: previewOf(s, card, nowDate),
    }
  })
  return { cards, due_total: dueTotal?.n ?? 0, new_left: Math.max(0, newLeft - newRows.length) }
}

export async function reviewCard(env: Env, cardId: string, rating: number, durationMs: number | null): Promise<{
  due: number
  state: number
  preview: Record<1 | 2 | 3 | 4, number>
}> {
  if (![1, 2, 3, 4].includes(rating)) throw new HttpError(400, 'rating phải là 1..4')
  await assertCardNotRetired(env, cardId)
  const exists = await env.DB.prepare('SELECT id FROM cards WHERE id = ?1').bind(cardId).first()
  if (!exists) throw new HttpError(404, 'Không tìm thấy thẻ')

  const settings = await getSettings(env)
  const s = await scheduler(settings.desired_retention)
  const now = new Date()
  const row = await env.DB.prepare('SELECT fsrs FROM card_state WHERE card_id = ?1').bind(cardId).first<{ fsrs: string }>()
  const card = row ? hydrate(row.fsrs) : (s.newCard({ now }) as FsrsCard)
  const prevState = row ? Number(card.state) : 0
  const result = s.review({ card, grade: GRADES[rating - 1], now })
  const next = result.card
  const due = next.dueAt.getTime()

  await env.DB.batch([
    env.DB.prepare(
      `INSERT INTO card_state (card_id, due, state, reps, lapses, fsrs, updated_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)
       ON CONFLICT(card_id) DO UPDATE SET due = ?2, state = ?3, reps = ?4, lapses = ?5, fsrs = ?6, updated_at = ?7`,
    ).bind(cardId, due, Number(next.state), next.reps, next.lapses, JSON.stringify(next), now.getTime()),
    env.DB.prepare(
      `INSERT INTO review_log (card_id, rating, prev_state, next_due, duration_ms, revlog, reviewed_at)
       VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)`,
    ).bind(cardId, rating, prevState, due, durationMs, JSON.stringify(result.revlog), now.getTime()),
  ])
  return { due, state: Number(next.state), preview: previewOf(s, next, now) }
}

/** Forget scheduling for a card (it becomes new again). */
export async function resetCard(env: Env, cardId: string): Promise<void> {
  await assertCardNotRetired(env, cardId)
  await env.DB.prepare('DELETE FROM card_state WHERE card_id = ?1').bind(cardId).run()
}
