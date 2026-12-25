import { activeCardIdentityPredicate } from './card-identity'
import { Hono } from 'hono'
import type { WordBatch, WordCard, WordExtra, WordLookupResult } from '../shared/types'
import { lookupContexts, targetLanguage } from '../shared/language-lookup'
import { SYSTEM_TUTOR, complete, extractJson } from './ai'
import { type Env, HttpError, clampInt, dayStart, optStr, parseJson, str, uid } from './util'

export const wordsApi = new Hono<{ Bindings: Env }>()

async function body(c: { req: { json(): Promise<unknown> } }): Promise<Record<string, unknown>> {
  try {
    return (await c.req.json()) as Record<string, unknown>
  } catch {
    throw new HttpError(400, 'Dữ liệu gửi lên không phải JSON hợp lệ.')
  }
}

interface Row {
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
  extra: string | null
  track_id: string
  track_name: string
  lang: string
  deck_name: string
  due: number | null
  state: number | null
}

const COLS = `c.id, c.deck_id, c.front, c.back, c.reading, c.han_viet, c.example, c.tags, c.source, c.suspended, c.extra,
  d.track_id, d.name AS deck_name, t.name AS track_name, t.lang, cs.due, cs.state`

// Vocabulary only: grammar, sentence-pattern and linking-word decks are not "words".
const WORDS_ONLY = `t.lang IS NOT NULL AND c.suspended = 0 AND c.source != 'mistake' AND d.source != 'mistake'
  AND d.id NOT LIKE '%grammar%' AND d.id NOT LIKE '%pattern%' AND d.id NOT LIKE '%linking%' AND d.id NOT LIKE '%confusing%'`

const list = (a: unknown, max: number, len: number): string[] =>
  Array.isArray(a)
    ? a
        .filter((s): s is string => typeof s === 'string' && !!s.trim())
        .map((s) => s.trim().slice(0, len))
        .slice(0, max)
    : []

/** Keep only known fields with sane sizes; null when nothing useful is left. */
export function cleanExtra(x: unknown): WordExtra | null {
  if (!x || typeof x !== 'object') return null
  const o = x as Record<string, unknown>
  const out: WordExtra = {}
  const s = (v: unknown, n: number) => (typeof v === 'string' && v.trim() ? v.trim().slice(0, n) : undefined)
  const pos = s(o.pos, 40)
  const def_en = s(o.def_en, 300)
  const tip = s(o.tip, 300)
  if (pos) out.pos = pos
  if (def_en) out.def_en = def_en
  if (tip) out.tip = tip
  for (const k of ['examples', 'collocations', 'synonyms', 'antonyms', 'family'] as const) {
    const v = list(o[k], k === 'examples' ? 3 : 8, k === 'examples' ? 300 : 120)
    if (v.length) out[k] = v
  }
  return Object.keys(out).length ? out : null
}

const toWord = (r: Row, kind: 'due' | 'new'): WordCard => ({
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
  deck_name: r.deck_name,
  extra: cleanExtra(parseJson<unknown>(r.extra, null)),
  kind,
})

/**
 * A fresh batch on every call: cards that are due first (random among them, so a refresh does not repeat the same
 * five), then new cards from a window at the start of the unstudied pile so the course still moves forward in order.
 */
wordsApi.get('/words', async (c) => {
  const env = c.env
  const n = clampInt(c.req.query('n'), 1, 10, 5)
  const now = Date.now()
  let track = c.req.query('track') || null
  // No course chosen: pick one at random (preferring courses that have reviews owed) so a batch stays in one language.
  if (!track) {
    const avail = await env.DB.prepare(
      `SELECT d.track_id AS id,
         sum(CASE WHEN cs.card_id IS NOT NULL AND cs.due <= ?1 THEN 1 ELSE 0 END) AS due,
         sum(CASE WHEN cs.card_id IS NULL THEN 1 ELSE 0 END) AS fresh
       FROM cards c JOIN decks d ON d.id = c.deck_id JOIN tracks t ON t.id = d.track_id
       LEFT JOIN card_state cs ON cs.card_id = c.id
       WHERE ${WORDS_ONLY} GROUP BY d.track_id`,
    )
      .bind(now)
      .all<{ id: string; due: number; fresh: number }>()
    const withDue = avail.results.filter((r) => r.due > 0)
    const pool = withDue.length ? withDue : avail.results.filter((r) => r.fresh > 0)
    if (pool.length) track = pool[Math.floor(Math.random() * pool.length)].id
  }
  const tf = track ? 'AND d.track_id = ?2' : 'AND ?2 IS NULL'

  const due = await env.DB.prepare(
    `SELECT ${COLS} FROM cards c JOIN decks d ON d.id = c.deck_id JOIN tracks t ON t.id = d.track_id
     JOIN card_state cs ON cs.card_id = c.id
     WHERE ${WORDS_ONLY} AND cs.due <= ?1 ${tf} ORDER BY RANDOM() LIMIT ?3`,
  )
    .bind(now, track, n)
    .all<Row>()
  const words = due.results.map((r) => toWord(r, 'due'))

  if (words.length < n) {
    const fresh = await env.DB.prepare(
      `SELECT * FROM (
         SELECT ${COLS},
           ROW_NUMBER() OVER (PARTITION BY d.track_id ORDER BY d.created_at, d.id, c.position, c.created_at) AS rn
         FROM cards c JOIN decks d ON d.id = c.deck_id JOIN tracks t ON t.id = d.track_id
         LEFT JOIN card_state cs ON cs.card_id = c.id
         WHERE ${WORDS_ONLY} AND cs.card_id IS NULL AND ?1 >= 0 ${tf}
       ) WHERE rn <= 60 ORDER BY RANDOM() LIMIT ?3`,
    )
      .bind(now, track, n - words.length)
      .all<Row>()
    words.push(...fresh.results.map((r) => toWord(r, 'new')))
  }

  const counts = await env.DB.prepare(
    `SELECT
       sum(CASE WHEN cs.card_id IS NOT NULL AND cs.due <= ?1 THEN 1 ELSE 0 END) AS due_total,
       sum(CASE WHEN cs.card_id IS NULL THEN 1 ELSE 0 END) AS new_total
     FROM cards c JOIN decks d ON d.id = c.deck_id JOIN tracks t ON t.id = d.track_id
     LEFT JOIN card_state cs ON cs.card_id = c.id
     WHERE ${WORDS_ONLY} ${tf}`,
  )
    .bind(now, track)
    .first<{ due_total: number | null; new_total: number | null }>()
  const today = await env.DB.prepare('SELECT count(*) AS n FROM review_log WHERE reviewed_at >= ?1').bind(dayStart(env)).first<{ n: number }>()
  const tracks = await env.DB.prepare('SELECT id, name, lang FROM tracks WHERE lang IS NOT NULL ORDER BY created_at, id').all<{ id: string; name: string; lang: string }>()

  const out: WordBatch = {
    words: words.sort(() => Math.random() - 0.5),
    due_total: counts?.due_total ?? 0,
    new_total: counts?.new_total ?? 0,
    reviewed_today: today?.n ?? 0,
    track,
    tracks: tracks.results,
  }
  return c.json(out)
})

interface Basic {
  id: string
  front: string
  back: string
  example: string | null
  lang: string
}

const EXTRA_SHAPE =
  '{"pos":"word class in the target language, short","def_en":"one short definition in simple English (or in the target language for non-English courses)",' +
  '"collocations":["2-4 common word combinations containing the word"],"synonyms":[],"antonyms":[],"family":["related word forms, e.g. decide, decision, decisive"],' +
  '"examples":["1 more natural sentence with the word, followed by its Vietnamese translation in parentheses"],"tip":"a short Vietnamese memory hint, or empty"}'

async function enrich(env: Env, rows: Basic[]): Promise<Map<string, WordExtra>> {
  const items = rows.map((r, i) => `${i + 1}. ${r.front} — ${r.back}${r.example ? ` — e.g. ${r.example}` : ''} [${r.lang}]`).join('\n')
  const out = await complete(
    env,
    'word-extra',
    [
      { role: 'system', content: SYSTEM_TUTOR },
      {
        role: 'user',
        content:
          `Enrich these vocabulary items for a Vietnamese learner. Be accurate; use empty arrays when a field does not apply (do not invent antonyms). Collocations and synonyms must be real, common ones.\n${items}\n\n` +
          `Return ONLY JSON: {"words":[{"n":1,"extra":${EXTRA_SHAPE}}]} with one entry per item, n = the item number.`,
      },
    ],
    (text) => {
      const j = extractJson(text) as { words?: unknown } | unknown[]
      const arr = Array.isArray(j) ? j : (j as { words?: unknown }).words
      if (!Array.isArray(arr)) throw new Error('Thiếu mảng words')
      const m = new Map<number, WordExtra>()
      for (const it of arr as { n?: unknown; extra?: unknown }[]) {
        const n = Number(it?.n)
        const x = cleanExtra(it?.extra)
        if (Number.isInteger(n) && x) m.set(n, x)
      }
      if (!m.size) throw new Error('Không có dữ liệu hợp lệ')
      return { m }
    },
    { maxTokens: 2500, temperature: 0.3 },
  )
  const res = new Map<string, WordExtra>()
  out.m.forEach((x, n) => {
    const r = rows[n - 1]
    if (r) res.set(r.id, x)
  })
  return res
}

/** Fill the rich fields for up to 8 words in one AI call and store them on the cards. */
wordsApi.post('/words/enrich', async (c) => {
  const b = await body(c)
  const want = Array.isArray(b.ids) ? b.ids.filter((x): x is string => typeof x === 'string').slice(0, 8) : []
  if (!want.length) throw new HttpError(400, 'Chưa chọn từ nào.')
  const rows = (
    await c.env.DB.prepare(
      `SELECT c.id, c.front, c.back, c.example, t.lang FROM cards c JOIN decks d ON d.id = c.deck_id JOIN tracks t ON t.id = d.track_id
       WHERE c.id IN (${want.map((_, i) => `?${i + 1}`).join(',')}) AND t.lang IS NOT NULL`,
    )
      .bind(...want)
      .all<Basic>()
  ).results
  if (!rows.length) throw new HttpError(404, 'Không tìm thấy từ.')
  const extras = await enrich(c.env, rows)
  await c.env.DB.batch([...extras].map(([id, x]) => c.env.DB.prepare('UPDATE cards SET extra = ?2 WHERE id = ?1').bind(id, JSON.stringify(x))))
  return c.json({ extras: Object.fromEntries(extras) })
})

/** Context-specific usage is a draft for learner review, never an automatic card. */
wordsApi.post('/words/lookup', async (c) => {
  const b = await body(c)
  const track = await c.env.DB.prepare('SELECT id, name, lang FROM tracks WHERE id=?1 AND lang IS NOT NULL')
    .bind(str(b.track_id, 100)).first<{ id: string; name: string; lang: string }>()
  if (!track) throw new HttpError(400, 'Chọn một khóa ngoại ngữ để tra từ.')
  const term = str(b.term, 100).trim()
  if (term.length < 2) throw new HttpError(400, 'Nhập một từ hoặc cụm từ có ít nhất 2 ký tự.')
  const context = str(b.context, 30)
  const selectedContext = lookupContexts(track.lang).find((option) => option.id === context)
  if (!selectedContext) throw new HttpError(400, 'Ngữ cảnh không phù hợp với khóa ngoại ngữ này.')
  const existing = await c.env.DB.prepare(`SELECT c.id,c.deck_id FROM cards c JOIN decks d ON d.id=c.deck_id WHERE d.track_id=?1 AND lower(c.front)=lower(?2) AND c.suspended=0 AND ${activeCardIdentityPredicate} LIMIT 1`)
    .bind(track.id, term).first<{ id: string; deck_id: string }>()
  const draft = await complete(c.env, 'word-context-lookup', [
    { role: 'system', content: SYSTEM_TUTOR },
    { role: 'user', content: `For a Vietnamese learner of ${targetLanguage(track.lang)} in the course ${JSON.stringify(track.name)} (${track.lang}), explain the word or phrase ${JSON.stringify(term)} for ${selectedContext.prompt}. Give its Vietnamese meaning, one natural target-language example with Vietnamese translation, a specific usage note, one common misuse with correction, and 2–4 genuine collocations or common combinations. Match the course level. For German nouns include article and plural where relevant; for French include gender or agreement where relevant; for Mandarin use simplified characters, pinyin with tone marks in reading, and a Hán Việt reading only when meaningful. Otherwise reading should be IPA if appropriate and han_viet should be empty. Do not invent a dictionary citation or official exam score. Return only JSON: {"back":"Vietnamese meaning","reading":"IPA or pinyin or empty","han_viet":"Hán Việt or empty","example":"target-language sentence (Vietnamese translation)","context_note":"short Vietnamese usage note","common_mistake":"wrong usage → correction in Vietnamese","collocations":["..."]}.` },
  ], (text) => {
    const o = extractJson(text) as Record<string, unknown>
    const required = (key: string, max: number) => typeof o[key] === 'string' ? (o[key] as string).trim().slice(0, max) : ''
    const back = required('back', 1000), example = required('example', 600), context_note = required('context_note', 600), common_mistake = required('common_mistake', 600)
    if (!back || !example || !context_note || !common_mistake) throw new Error('Thiếu trường giải thích từ vựng')
    return { back, reading: required('reading', 150) || null, han_viet: track.lang.toLowerCase().startsWith('zh') ? required('han_viet', 150) || null : null, example, context_note, common_mistake, extra: cleanExtra({ collocations: o.collocations, tip: `${context_note} Lỗi hay gặp: ${common_mistake}` }) }
  }, { maxTokens: 1100, temperature: 0.2 })
  const out: WordLookupResult = { front: term, ...draft, existing: existing ?? null }
  return c.json(out)
})

/** Add a word you met in real life. Only the word is required; the AI fills in meaning, IPA, example and extras. */
wordsApi.post('/words', async (c) => {
  const b = await body(c)
  const track = await c.env.DB.prepare('SELECT id, name, lang FROM tracks WHERE id = ?1 AND lang IS NOT NULL')
    .bind(str(b.track_id, 100))
    .first<{ id: string; name: string; lang: string }>()
  if (!track) throw new HttpError(404, 'Chọn một khoá ngoại ngữ để thêm từ.')
  const front = str(b.front, 200).trim()
  if (!front) throw new HttpError(400, 'Nhập từ cần thêm.')
  let back = str(b.back, 2000).trim()
  let reading = optStr(b.reading, 200)
  let hanViet = track.lang.toLowerCase().startsWith('zh') ? optStr(b.han_viet, 150) : null
  let example = optStr(b.example, 600)
  const dup = await c.env.DB.prepare('SELECT c.id FROM cards c JOIN decks d ON d.id = c.deck_id WHERE d.track_id = ?1 AND lower(c.front) = lower(?2) LIMIT 1')
    .bind(track.id, front)
    .first<{ id: string }>()
  if (dup) throw new HttpError(409, 'Từ này đã có trong khoá rồi.')

  let extra: WordExtra | null = back ? cleanExtra(b.extra) : null
  if (!back) {
    const filled = await complete(
      c.env,
      'word-new',
      [
        { role: 'system', content: SYSTEM_TUTOR },
        {
          role: 'user',
          content:
            `Course: ${track.name} (${track.lang}). Make a vocabulary entry for the word/phrase "${front}". ` +
            'back = Vietnamese meaning with part of speech in parentheses. reading = IPA (English/French/German) or pinyin with tone marks (Chinese). For Chinese, han_viet = the Hán Việt reading when meaningful; otherwise empty. ' +
            'example = one natural sentence in the target language followed by its Vietnamese translation in parentheses.\n' +
            `Return ONLY JSON: {"back":"","reading":"","han_viet":"","example":"","extra":${EXTRA_SHAPE}}`,
        },
      ],
      (text) => {
        const j = extractJson(text) as Record<string, unknown>
        const bk = typeof j.back === 'string' ? j.back.trim() : ''
        if (!bk) throw new Error('Thiếu nghĩa')
        return {
          back: bk.slice(0, 2000),
          reading: typeof j.reading === 'string' && j.reading.trim() ? j.reading.trim().slice(0, 200) : null,
          han_viet: typeof j.han_viet === 'string' && j.han_viet.trim() ? j.han_viet.trim().slice(0, 150) : null,
          example: typeof j.example === 'string' && j.example.trim() ? j.example.trim().slice(0, 600) : null,
          extra: cleanExtra(j.extra),
        }
      },
      { maxTokens: 1500, temperature: 0.3 },
    )
    back = filled.back
    reading = reading ?? filled.reading
    if (track.lang.toLowerCase().startsWith('zh')) hanViet = hanViet ?? filled.han_viet
    example = example ?? filled.example
    extra = filled.extra
  }

  const deckId = `${track.id}--mine`
  await c.env.DB.prepare("INSERT OR IGNORE INTO decks (id, track_id, name, description, source, created_at) VALUES (?1, ?2, 'Từ của tôi', 'Từ bạn gặp ngoài đời và tự thêm.', 'user', ?3)")
    .bind(deckId, track.id, Date.now())
    .run()
  const pos = await c.env.DB.prepare('SELECT coalesce(max(position), 0) AS p FROM cards WHERE deck_id = ?1').bind(deckId).first<{ p: number }>()
  const id = uid('c')
  await c.env.DB.prepare(
    `INSERT INTO cards (id, deck_id, front, back, reading, han_viet, example, tags, position, source, created_at, extra) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, '["mine"]', ?8, 'user', ?9, ?10)`,
  )
    .bind(id, deckId, front, back, reading, hanViet, example, (pos?.p ?? 0) + 1, Date.now(), extra ? JSON.stringify(extra) : null)
    .run()
  return c.json({ id })
})
