import { Hono } from 'hono'
import type { ChatMessage, ChatSaveResult, ChatThread, ChatThreadFull } from '../shared/types'
import { type Msg, SYSTEM_TUTOR, asText, complete, extractJson } from './ai'
import { type Env, HttpError, optStr, str, uid } from './util'

export const chatApi = new Hono<{ Bindings: Env }>()

async function body(c: { req: { json(): Promise<unknown> } }): Promise<Record<string, unknown>> {
  try {
    return (await c.req.json()) as Record<string, unknown>
  } catch {
    throw new HttpError(400, 'Dữ liệu gửi lên không phải JSON hợp lệ.')
  }
}

interface TrackRow {
  id: string
  name: string
  lang: string | null
  kind: string
}

const trackOf = (env: Env, id: string | null) =>
  id ? env.DB.prepare('SELECT id, name, lang, kind FROM tracks WHERE id = ?1').bind(id).first<TrackRow>() : Promise.resolve(null)

const THREAD_COLS = `t.id, t.title, t.track_id, t.created_at, t.updated_at, (SELECT count(*) FROM chat_messages m WHERE m.thread_id = t.id) AS messages`

async function getThread(env: Env, id: string): Promise<ChatThread> {
  const t = await env.DB.prepare(`SELECT ${THREAD_COLS} FROM chat_threads t WHERE t.id = ?1`).bind(id).first<ChatThread>()
  if (!t) throw new HttpError(404, 'Không tìm thấy cuộc trò chuyện.')
  return t
}

chatApi.get('/chat/threads', async (c) => {
  const rows = await c.env.DB.prepare(`SELECT ${THREAD_COLS} FROM chat_threads t ORDER BY t.updated_at DESC LIMIT 100`).all<ChatThread>()
  return c.json(rows.results)
})

chatApi.post('/chat/threads', async (c) => {
  const b = await body(c)
  const trackId = optStr(b.track_id, 100)
  if (trackId && !(await trackOf(c.env, trackId))) throw new HttpError(404, 'Không tìm thấy khoá học.')
  const id = uid('ch')
  const now = Date.now()
  await c.env.DB.prepare('INSERT INTO chat_threads (id, track_id, created_at, updated_at) VALUES (?1, ?2, ?3, ?3)').bind(id, trackId, now).run()
  return c.json(await getThread(c.env, id))
})

chatApi.get('/chat/threads/:id', async (c) => {
  const t = await getThread(c.env, c.req.param('id'))
  const list = await c.env.DB.prepare('SELECT id, thread_id, role, content, created_at FROM chat_messages WHERE thread_id = ?1 ORDER BY id').bind(t.id).all<ChatMessage>()
  const out: ChatThreadFull = { ...t, list: list.results }
  return c.json(out)
})

chatApi.put('/chat/threads/:id', async (c) => {
  const b = await body(c)
  const t = await getThread(c.env, c.req.param('id'))
  const title = optStr(b.title, 120)
  const hasTrack = 'track_id' in b
  const trackId = optStr(b.track_id, 100)
  if (hasTrack && trackId && !(await trackOf(c.env, trackId))) throw new HttpError(404, 'Không tìm thấy khoá học.')
  await c.env.DB.prepare('UPDATE chat_threads SET title = ?2, track_id = ?3 WHERE id = ?1')
    .bind(t.id, title ?? t.title, hasTrack ? trackId : t.track_id)
    .run()
  return c.json(await getThread(c.env, t.id))
})

chatApi.delete('/chat/threads/:id', async (c) => {
  await c.env.DB.prepare('DELETE FROM chat_threads WHERE id = ?1').bind(c.req.param('id')).run()
  return c.json({ ok: true })
})

/** Send a question: stores it, asks the AI with the recent history and the course context, stores and returns the answer. */
chatApi.post('/chat/threads/:id/messages', async (c) => {
  const b = await body(c)
  const t = await getThread(c.env, c.req.param('id'))
  const text = str(b.content, 6000).trim()
  if (!text) throw new HttpError(400, 'Nhập câu hỏi trước khi gửi.')
  const page = optStr(b.page, 200)
  const track = await trackOf(c.env, t.track_id)

  const hist = await c.env.DB.prepare('SELECT role, content FROM chat_messages WHERE thread_id = ?1 ORDER BY id DESC LIMIT 14').bind(t.id).all<{ role: 'user' | 'assistant'; content: string }>()
  const messages: Msg[] = [
    {
      role: 'system',
      content:
        SYSTEM_TUTOR +
        ' You are the chat assistant inside the learner’s study app. Answer the question directly first, then add a short example or memory tip. Use short Markdown (bold, lists, tables only when helpful). Keep answers under ~300 words unless asked for more.' +
        (track ? ` The learner is currently studying "${track.name}"${track.lang ? ` (language code ${track.lang}); give target-language examples with a Vietnamese translation in parentheses` : ''}.` : '') +
        (page ? ` They are looking at the page: ${page}.` : ''),
    },
    ...hist.results.reverse().map((m) => ({ role: m.role, content: m.content.slice(0, 4000) })),
    { role: 'user', content: text },
  ]
  const out = await complete(c.env, 'chat', messages, asText, { maxTokens: 1500, temperature: 0.4 })

  const now = Date.now()
  const [u, a] = await c.env.DB.batch([
    c.env.DB.prepare("INSERT INTO chat_messages (thread_id, role, content, created_at) VALUES (?1, 'user', ?2, ?3)").bind(t.id, text, now),
    c.env.DB.prepare("INSERT INTO chat_messages (thread_id, role, content, created_at) VALUES (?1, 'assistant', ?2, ?3)").bind(t.id, out.text, now + 1),
    c.env.DB.prepare("UPDATE chat_threads SET updated_at = ?2, title = CASE WHEN title = 'Cuộc trò chuyện mới' THEN ?3 ELSE title END WHERE id = ?1").bind(t.id, now + 1, text.replace(/\s+/g, ' ').slice(0, 60)),
  ])
  const list: ChatMessage[] = [
    { id: Number(u.meta.last_row_id), thread_id: t.id, role: 'user', content: text, created_at: now },
    { id: Number(a.meta.last_row_id), thread_id: t.id, role: 'assistant', content: out.text, created_at: now + 1 },
  ]
  return c.json({ messages: list, thread: await getThread(c.env, t.id) })
})

async function messageText(env: Env, id: number, override: unknown): Promise<{ text: string; thread: string }> {
  const m = await env.DB.prepare('SELECT content, thread_id FROM chat_messages WHERE id = ?1').bind(id).first<{ content: string; thread_id: string }>()
  if (!m) throw new HttpError(404, 'Không tìm thấy tin nhắn.')
  const sel = typeof override === 'string' ? override.trim().slice(0, 6000) : ''
  return { text: sel || m.content, thread: m.thread_id }
}

const clean = (v: unknown, max: number) => (typeof v === 'string' && v.trim() ? v.trim().slice(0, max) : null)

/** Turn (a selection of) an answer into flashcards in the deck "Từ hỏi AI" of the chosen course. */
chatApi.post('/chat/messages/:id/cards', async (c) => {
  const b = await body(c)
  const track = await trackOf(c.env, str(b.track_id, 100))
  if (!track) throw new HttpError(400, 'Chọn khoá học để lưu thẻ.')
  const { text } = await messageText(c.env, Number(c.req.param('id')), b.text)
  const lang = track.lang
  const made = await complete(
    c.env,
    'chat-cards',
    [
      { role: 'system', content: SYSTEM_TUTOR },
      {
        role: 'user',
        content:
          `Course: ${track.name}${lang ? ` (${lang})` : ''}. From the text below, make 1 to 10 flashcards for the most useful things to memorise (vocabulary, phrases, rules, definitions). One idea per card. ` +
          (lang
            ? 'front = the word/phrase/pattern in the target language; back = concise Vietnamese meaning (with part of speech); reading = IPA or pinyin if applicable; example = one natural target-language sentence followed by its Vietnamese translation in parentheses.'
            : 'front = a short question or term; back = a concise Vietnamese answer; example = optional short example.') +
          `\nReturn ONLY JSON: {"cards":[{"front":"","back":"","reading":"","example":""}]}\n\nTEXT:\n${text}`,
      },
    ],
    (raw) => {
      const j = extractJson(raw) as { cards?: Record<string, unknown>[] }
      const cards = (j.cards ?? [])
        .map((x) => ({ front: clean(x.front, 300), back: clean(x.back, 1500), reading: clean(x.reading, 200), example: clean(x.example, 600) }))
        .filter((x): x is { front: string; back: string; reading: string | null; example: string | null } => !!x.front && !!x.back)
        .slice(0, 10)
      if (!cards.length) throw new Error('Không tạo được thẻ')
      return { cards }
    },
    { maxTokens: 2000, temperature: 0.3 },
  )

  const deckId = `${track.id}--chat`
  await c.env.DB.prepare("INSERT OR IGNORE INTO decks (id, track_id, name, description, source, created_at) VALUES (?1, ?2, 'Từ hỏi AI', 'Thẻ tạo từ các câu trả lời trong khung chat.', 'user', ?3)")
    .bind(deckId, track.id, Date.now())
    .run()
  const pos = await c.env.DB.prepare('SELECT coalesce(max(position), 0) AS p FROM cards WHERE deck_id = ?1').bind(deckId).first<{ p: number }>()
  const existing = new Set(
    (await c.env.DB.prepare('SELECT lower(c.front) AS f FROM cards c JOIN decks d ON d.id = c.deck_id WHERE d.track_id = ?1').bind(track.id).all<{ f: string }>()).results.map((r) => r.f),
  )
  const fresh = made.cards.filter((x) => {
    const k = x.front.toLowerCase()
    if (existing.has(k)) return false
    existing.add(k)
    return true
  })
  const now = Date.now()
  if (fresh.length) {
    await c.env.DB.batch(
      fresh.map((x, i) =>
        c.env.DB.prepare(`INSERT INTO cards (id, deck_id, front, back, reading, example, tags, position, source, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, '["chat"]', ?7, 'ai', ?8)`).bind(
          uid('c'),
          deckId,
          x.front,
          x.back,
          x.reading,
          x.example,
          (pos?.p ?? 0) + i + 1,
          now,
        ),
      ),
    )
  }
  const res: ChatSaveResult = { kind: 'cards', added: fresh.length, skipped: made.cards.length - fresh.length, deck_id: deckId }
  return c.json(res)
})

/** Turn (a selection of) an answer into a reading lesson in the library of the chosen course. */
chatApi.post('/chat/messages/:id/lesson', async (c) => {
  const b = await body(c)
  const track = await trackOf(c.env, str(b.track_id, 100))
  if (!track) throw new HttpError(400, 'Chọn khoá học để lưu bài.')
  const { text } = await messageText(c.env, Number(c.req.param('id')), b.text)
  const made = await complete(
    c.env,
    'chat-lesson',
    [
      { role: 'system', content: SYSTEM_TUTOR },
      {
        role: 'user',
        content:
          `Course: ${track.name}. Rewrite the text below as a compact study lesson in Vietnamese (Markdown, ## headings, short paragraphs, examples, a final "Ghi nhớ" list). Keep every fact from the text and add nothing you are unsure of. ` +
          'Return ONLY JSON: {"title":"short title","summary":"one sentence","body":"markdown"}\n\nTEXT:\n' +
          text,
      },
    ],
    (raw) => {
      const j = extractJson(raw) as Record<string, unknown>
      const title = clean(j.title, 120)
      const bd = clean(j.body, 20000)
      if (!title || !bd) throw new Error('Thiếu tiêu đề hoặc nội dung')
      return { title, summary: clean(j.summary, 300) ?? '', body: bd }
    },
    { maxTokens: 2500, temperature: 0.3 },
  )

  const slugBase =
    made.title
      .normalize('NFKD')
      .replace(/[̀-ͯ]/g, '')
      .replace(/đ/gi, 'd')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '')
      .slice(0, 50) || 'bai-hoi-ai'
  let slug = slugBase
  for (let n = 2; await c.env.DB.prepare('SELECT 1 FROM articles WHERE id = ?1').bind(`${track.id}/${slug}`).first(); n++) slug = `${slugBase}-${n}`
  const now = Date.now()
  await c.env.DB.prepare(
    `INSERT INTO articles (id, track_id, slug, title, summary, category, level, minutes, position, tags, body, source, created_at, updated_at)
     VALUES (?1, ?2, ?3, ?4, ?5, 'Hỏi AI', NULL, ?6, 0, '["chat"]', ?7, 'user', ?8, ?8)`,
  )
    .bind(`${track.id}/${slug}`, track.id, slug, made.title, made.summary, Math.max(1, Math.round(made.body.split(/\s+/).length / 180)), made.body, now)
    .run()
  const res: ChatSaveResult = { kind: 'lesson', article_id: `${track.id}/${slug}`, title: made.title }
  return c.json(res)
})
