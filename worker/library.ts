import { Hono } from 'hono'
import type { Article, ArticleConcept, ArticleSummary } from '../shared/types'
import { type Env, HttpError, clampInt, optStr, parseJson, str } from './util'

export const libraryApi = new Hono<{ Bindings: Env }>()

async function body(c: { req: { json(): Promise<unknown> } }): Promise<Record<string, unknown>> {
  try {
    return (await c.req.json()) as Record<string, unknown>
  } catch {
    throw new HttpError(400, 'Dữ liệu gửi lên không phải JSON hợp lệ.')
  }
}

interface Row {
  id: string
  track_id: string
  track_name: string
  slug: string
  title: string
  summary: string
  category: string
  level: string | null
  minutes: number | null
  position: number
  tags: string
  source: ArticleSummary['source']
  read_at: number | null
  updated_at: number
  body?: string
}

const COLS = `a.id, a.track_id, t.name AS track_name, a.slug, a.title, a.summary, a.category, a.level, a.minutes, a.position, a.tags,
  a.source, p.read_at, a.updated_at`
const FROM = `FROM articles a JOIN tracks t ON t.id = a.track_id LEFT JOIN article_progress p ON p.article_id = a.id`

const readMinutes = (text: string) => Math.max(1, Math.round(text.split(/\s+/).length / 180))

function toSummary(r: Row): ArticleSummary {
  return {
    id: r.id,
    track_id: r.track_id,
    track_name: r.track_name,
    slug: r.slug,
    title: r.title,
    summary: r.summary,
    category: r.category,
    level: r.level,
    minutes: r.minutes,
    position: r.position,
    tags: parseJson<string[]>(r.tags, []),
    source: r.source,
    read: r.read_at != null,
    updated_at: r.updated_at,
  }
}

/** Escape LIKE wildcards so a search for "100%" matches literally. */
const likeEscape = (s: string) => s.replace(/[\\%_]/g, (m) => '\\' + m)

libraryApi.get('/library', async (c) => {
  const track = c.req.query('track')
  const q = (c.req.query('q') ?? '').trim().slice(0, 100)
  const where: string[] = []
  const args: (string | number)[] = []
  if (track) {
    args.push(track)
    where.push(`a.track_id = ?${args.length}`)
  }
  if (q) {
    args.push(`%${likeEscape(q)}%`)
    where.push(`(a.title LIKE ?${args.length} ESCAPE '\\' OR a.summary LIKE ?${args.length} ESCAPE '\\' OR a.body LIKE ?${args.length} ESCAPE '\\')`)
  }
  const sql = `SELECT ${COLS} ${FROM} ${where.length ? 'WHERE ' + where.join(' AND ') : ''}
    ORDER BY t.created_at, t.name, a.category, a.position, a.title LIMIT 600`
  const r = await c.env.DB.prepare(sql)
    .bind(...args)
    .all<Row>()
  return c.json(r.results.map(toSummary))
})

async function loadArticle(env: Env, id: string): Promise<Article> {
  const r = await env.DB.prepare(`SELECT ${COLS}, a.body ${FROM} WHERE a.id = ?1`).bind(id).first<Row>()
  const concepts = await env.DB.prepare(
    `SELECT c.id, c.title, c.kind, cc.role
     FROM content_concepts cc JOIN concepts c ON c.id = cc.concept_id
     WHERE cc.content_type = 'article' AND cc.content_id = ?1 ORDER BY c.title`,
  ).bind(id).all<ArticleConcept>()
  if (!r) throw new HttpError(404, 'Không tìm thấy bài đọc này. Có thể nó đã bị xoá.')
  const sibs = await env.DB.prepare(
    'SELECT id, title FROM articles WHERE track_id = ?1 AND category = ?2 ORDER BY position, title',
  )
    .bind(r.track_id, r.category)
    .all<{ id: string; title: string }>()
  const i = sibs.results.findIndex((s) => s.id === id)
  return {
    ...toSummary(r),
    body: r.body ?? '',
    concepts: concepts.results,
    prev: i > 0 ? sibs.results[i - 1] : null,
    next: i >= 0 && i < sibs.results.length - 1 ? sibs.results[i + 1] : null,
  }
}

libraryApi.get('/library/:track/:slug', async (c) => c.json(await loadArticle(c.env, `${c.req.param('track')}/${c.req.param('slug')}`)))

libraryApi.put('/library/:track/:slug/read', async (c) => {
  const id = `${c.req.param('track')}/${c.req.param('slug')}`
  const b = await body(c)
  const exists = await c.env.DB.prepare('SELECT 1 FROM articles WHERE id = ?1').bind(id).first()
  if (!exists) throw new HttpError(404, 'Không tìm thấy bài đọc này.')
  if (b.read === false) await c.env.DB.prepare('DELETE FROM article_progress WHERE article_id = ?1').bind(id).run()
  else await c.env.DB.prepare('INSERT OR REPLACE INTO article_progress (article_id, read_at) VALUES (?1, ?2)').bind(id, Date.now()).run()
  return c.json({ ok: true })
})

libraryApi.post('/library', async (c) => {
  const b = await body(c)
  const trackId = str(b.track_id)
  const title = str(b.title, 200)
  const text = str(b.body, 200_000)
  if (!trackId || !(await c.env.DB.prepare('SELECT 1 FROM tracks WHERE id = ?1').bind(trackId).first())) throw new HttpError(400, 'Chọn lộ trình cho bài viết.')
  if (!title || !text) throw new HttpError(400, 'Bài viết cần có tiêu đề và nội dung.')
  let slugBase = title
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/đ/gi, 'd')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 50)
  if (!slugBase) slugBase = 'bai-viet'
  let slug = slugBase
  for (let n = 2; await c.env.DB.prepare('SELECT 1 FROM articles WHERE id = ?1').bind(`${trackId}/${slug}`).first(); n++) slug = `${slugBase}-${n}`
  const now = Date.now()
  await c.env.DB.prepare(
    `INSERT INTO articles (id, track_id, slug, title, summary, category, level, minutes, position, tags, body, source, created_at, updated_at)
     VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, 0, ?9, ?10, 'user', ?11, ?11)`,
  )
    .bind(`${trackId}/${slug}`, trackId, slug, title, str(b.summary, 500), str(b.category, 80) || 'Của tôi', optStr(b.level, 40), readMinutes(text), JSON.stringify(Array.isArray(b.tags) ? b.tags.filter((t): t is string => typeof t === 'string').slice(0, 10) : []), text, now)
    .run()
  return c.json({ id: `${trackId}/${slug}` })
})

libraryApi.put('/library/:track/:slug', async (c) => {
  const id = `${c.req.param('track')}/${c.req.param('slug')}`
  const cur = await c.env.DB.prepare('SELECT source FROM articles WHERE id = ?1').bind(id).first<{ source: string }>()
  if (!cur) throw new HttpError(404, 'Không tìm thấy bài đọc này.')
  if (cur.source === 'seed') throw new HttpError(400, 'Bài có sẵn của app không sửa được ở đây. Sửa file trong content/ rồi push lên GitHub, hoặc tạo bản sao của riêng bạn.')
  const b = await body(c)
  const text = typeof b.body === 'string' ? b.body.slice(0, 200_000) : null
  await c.env.DB.prepare(
    `UPDATE articles SET title = COALESCE(?2, title), summary = COALESCE(?3, summary), category = COALESCE(?4, category), body = COALESCE(?5, body),
       minutes = COALESCE(?6, minutes), updated_at = ?7 WHERE id = ?1`,
  )
    .bind(id, optStr(b.title, 200), typeof b.summary === 'string' ? b.summary.slice(0, 500) : null, optStr(b.category, 80), text, text ? readMinutes(text) : clampInt(b.minutes, 1, 600, 0) || null, Date.now())
    .run()
  return c.json({ ok: true })
})

libraryApi.delete('/library/:track/:slug', async (c) => {
  const id = `${c.req.param('track')}/${c.req.param('slug')}`
  const cur = await c.env.DB.prepare('SELECT source FROM articles WHERE id = ?1').bind(id).first<{ source: string }>()
  if (!cur) return c.json({ ok: true })
  if (cur.source === 'seed') throw new HttpError(400, 'Bài có sẵn của app không xoá được ở đây. Nó sẽ được nạp lại ở lần deploy sau. Muốn bỏ hẳn thì xoá file trong content/.')
  await c.env.DB.prepare('DELETE FROM articles WHERE id = ?1').bind(id).run()
  return c.json({ ok: true })
})
