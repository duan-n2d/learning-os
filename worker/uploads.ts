import { Hono } from 'hono'
import { parse as parseYaml } from 'yaml'
import type { ImportRecord, UploadKind, UploadPreview } from '../shared/types'
import { type Env, HttpError, parseJson, slug as slugify, str, uid } from './util'

/**
 * Upload content as text: the browser reads the file and posts its text, so no object storage is needed.
 * Everything that is added carries an import id, so one upload can be removed as a unit.
 */
export const uploadsApi = new Hono<{ Bindings: Env }>()

const MAX_BYTES = 1_000_000
const MAX_CARDS = 3000
const MAX_QUESTIONS = 800

async function body(c: { req: { json(): Promise<unknown> } }): Promise<Record<string, unknown>> {
  try {
    return (await c.req.json()) as Record<string, unknown>
  } catch {
    throw new HttpError(400, 'Dữ liệu gửi lên không phải JSON hợp lệ.')
  }
}

// ---------- parsing ----------

interface CardIn {
  front: string
  back: string
  reading: string | null
  han_viet: string | null
  example: string | null
  tags: string[]
  deck: string | null
}

interface QuestionIn {
  type: 'single' | 'multi' | 'text' | 'essay'
  stem: string
  options: string[] | null
  answer: unknown
  explanation: string
  difficulty: number
}

interface ArticleIn {
  title: string
  summary: string
  category: string
  level: string | null
  tags: string[]
  body: string
  position: number
}

interface Parsed {
  kind: UploadKind
  format: string
  cards: CardIn[]
  questions: QuestionIn[]
  questionDomain: string | null
  article: ArticleIn | null
  total: number
  warnings: string[]
  errors: string[]
}

/** RFC 4180-style CSV/TSV: quoted fields, doubled quotes, newlines inside quotes. */
export function parseDelimited(text: string, delim: string): string[][] {
  const rows: string[][] = []
  let row: string[] = []
  let field = ''
  let quoted = false
  const s = text.replace(/^﻿/, '')
  for (let i = 0; i < s.length; i++) {
    const ch = s[i]
    if (quoted) {
      if (ch === '"') {
        if (s[i + 1] === '"') {
          field += '"'
          i++
        } else quoted = false
      } else field += ch
    } else if (ch === '"' && field === '') quoted = true
    else if (ch === delim) {
      row.push(field)
      field = ''
    } else if (ch === '\n' || ch === '\r') {
      if (ch === '\r' && s[i + 1] === '\n') i++
      row.push(field)
      field = ''
      if (row.some((f) => f.trim() !== '')) rows.push(row)
      row = []
    } else field += ch
  }
  row.push(field)
  if (row.some((f) => f.trim() !== '')) rows.push(row)
  return rows
}

const COLUMN_ALIASES: Record<string, keyof CardIn> = {
  front: 'front', word: 'front', term: 'front', question: 'front', 'mặt trước': 'front', 'từ': 'front',
  back: 'back', meaning: 'back', answer: 'back', definition: 'back', 'mặt sau': 'back', 'nghĩa': 'back',
  reading: 'reading', ipa: 'reading', pinyin: 'reading', 'phiên âm': 'reading',
  han_viet: 'han_viet', hanviet: 'han_viet', 'hán việt': 'han_viet',
  example: 'example', sentence: 'example', 'ví dụ': 'example',
  tags: 'tags', tag: 'tags',
  deck: 'deck', 'bộ thẻ': 'deck',
}

const opt = (v: unknown, max = 2000): string | null => {
  if (v == null) return null
  const t = String(v).trim()
  return t ? t.slice(0, max) : null
}

const splitTags = (v: unknown): string[] =>
  Array.isArray(v)
    ? v.map((x) => String(x).trim()).filter(Boolean).slice(0, 8)
    : String(v ?? '')
        .split(/[;,|]/)
        .map((x) => x.trim())
        .filter(Boolean)
        .slice(0, 8)

function cardFromObject(o: Record<string, unknown>): CardIn | null {
  const get = (k: string) => (o[k] ?? o[k.toUpperCase()] ?? null) as unknown
  const front = opt(get('front'), 2000)
  const back = opt(get('back'), 5000)
  if (!front || !back) return null
  return {
    front,
    back,
    reading: opt(get('reading'), 300),
    han_viet: opt(get('han_viet'), 200)?.toUpperCase() ?? null,
    example: opt(get('example'), 1500),
    tags: splitTags(get('tags')),
    deck: opt(get('deck'), 120),
  }
}

function parseCards(text: string, format: string, p: Parsed) {
  let objs: Record<string, unknown>[] = []
  if (format === 'csv' || format === 'tsv') {
    const delim = format === 'tsv' ? '\t' : text.split('\n', 1)[0].includes(';') && !text.split('\n', 1)[0].includes(',') ? ';' : ','
    const rows = parseDelimited(text, delim)
    if (rows.length < 2) {
      p.errors.push('File CSV cần một dòng tiêu đề (front, back, ...) và ít nhất một dòng dữ liệu.')
      return
    }
    const header = rows[0].map((h) => COLUMN_ALIASES[h.trim().toLowerCase()] ?? null)
    if (!header.includes('front') || !header.includes('back')) {
      p.errors.push('Dòng tiêu đề phải có cột front và back (hoặc word và meaning). Tải file mẫu để xem đúng định dạng.')
      return
    }
    objs = rows.slice(1).map((r) => {
      const o: Record<string, unknown> = {}
      header.forEach((h, i) => {
        if (h && r[i] != null) o[h] = r[i]
      })
      return o
    })
  } else {
    const doc = format === 'json' ? JSON.parse(text) : parseYaml(text)
    const list = Array.isArray(doc) ? doc : Array.isArray(doc?.cards) ? doc.cards : null
    if (!list) {
      p.errors.push('Không thấy danh sách thẻ. Cần một mảng, hoặc một đối tượng có khoá "cards".')
      return
    }
    objs = list as Record<string, unknown>[]
  }
  p.total = objs.length
  if (objs.length > MAX_CARDS) {
    p.errors.push(`File có ${objs.length} thẻ, tối đa ${MAX_CARDS} thẻ mỗi lần. Hãy chia nhỏ file.`)
    return
  }
  const seen = new Set<string>()
  objs.forEach((o, i) => {
    const c = o && typeof o === 'object' ? cardFromObject(o) : null
    if (!c) {
      if (p.warnings.length < 8) p.warnings.push(`Dòng ${i + 1}: thiếu mặt trước hoặc mặt sau, đã bỏ qua.`)
      return
    }
    const k = c.front.toLowerCase()
    if (seen.has(k)) {
      if (p.warnings.length < 8) p.warnings.push(`Dòng ${i + 1}: "${c.front}" trùng với dòng trên trong cùng file, đã bỏ qua.`)
      return
    }
    seen.add(k)
    p.cards.push(c)
  })
  if (objs.length > 0 && p.cards.length === 0) p.errors.push('Không có thẻ hợp lệ. Kiểm tra cột front và back ở các dòng được báo bên trên.')
}

function checkQuestion(x: unknown, where: string, p: Parsed): QuestionIn | null {
  const o = x as Record<string, unknown>
  const stem = opt(o?.stem, 5000)
  const fail = (m: string) => {
    if (p.warnings.length < 8) p.warnings.push(`${where}: ${m}, đã bỏ qua.`)
    return null
  }
  if (!stem) return fail('thiếu nội dung câu hỏi (stem)')
  const explanation = String(o.explanation ?? '').slice(0, 3000)
  const difficulty = [1, 2, 3].includes(Number(o.difficulty)) ? Number(o.difficulty) : 2
  const options = Array.isArray(o.options) ? o.options.map((v) => String(v).trim()) : null
  switch (o.type) {
    case 'single': {
      if (!options || options.length < 2 || options.some((v) => !v)) return fail('single cần ít nhất 2 đáp án không rỗng')
      const a = Number(o.answer)
      if (!Number.isInteger(a) || a < 0 || a >= options.length) return fail('answer phải là chỉ số (từ 0) của một đáp án')
      return { type: 'single', stem, options, answer: a, explanation, difficulty }
    }
    case 'multi': {
      if (!options || options.length < 2 || options.some((v) => !v)) return fail('multi cần ít nhất 2 đáp án không rỗng')
      const a = Array.isArray(o.answer) ? [...new Set(o.answer.map(Number))].sort((m, n) => m - n) : []
      if (!a.length || a.some((n) => !Number.isInteger(n) || n < 0 || n >= options.length)) return fail('answer phải là danh sách chỉ số hợp lệ')
      return { type: 'multi', stem, options, answer: a, explanation, difficulty }
    }
    case 'text': {
      const a = (Array.isArray(o.answer) ? o.answer : [o.answer]).map((v) => String(v ?? '').trim()).filter(Boolean)
      if (!a.length) return fail('text cần ít nhất một đáp án chấp nhận')
      return { type: 'text', stem, options: null, answer: a, explanation, difficulty }
    }
    case 'essay': {
      const rubric = opt(o.answer, 4000)
      if (!rubric) return fail('essay cần answer là tiêu chí chấm điểm (rubric)')
      return { type: 'essay', stem, options: null, answer: rubric, explanation, difficulty }
    }
    default:
      return fail(`type "${String(o.type)}" không hợp lệ (dùng single, multi, text hoặc essay)`)
  }
}

function parseQuestions(text: string, format: string, p: Parsed) {
  const doc = format === 'json' ? JSON.parse(text) : parseYaml(text)
  const list = Array.isArray(doc) ? doc : Array.isArray(doc?.questions) ? doc.questions : null
  if (!list) {
    p.errors.push('Không thấy danh sách câu hỏi. Cần khoá "questions" (xem file mẫu).')
    return
  }
  p.questionDomain = !Array.isArray(doc) && typeof doc?.domain === 'string' ? doc.domain : null
  p.total = list.length
  if (list.length > MAX_QUESTIONS) {
    p.errors.push(`File có ${list.length} câu, tối đa ${MAX_QUESTIONS} câu mỗi lần.`)
    return
  }
  list.forEach((x: unknown, i: number) => {
    const q = checkQuestion(x, `Câu ${i + 1}`, p)
    if (q) p.questions.push(q)
  })
}

function parseArticle(text: string, filename: string, format: string, p: Parsed) {
  let meta: Record<string, unknown> = {}
  let md = text.replace(/^﻿/, '')
  const fm = md.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/)
  if (fm) {
    try {
      meta = (parseYaml(fm[1]) as Record<string, unknown>) ?? {}
    } catch {
      p.warnings.push('Phần front matter (giữa hai dòng ---) không đọc được, đã bỏ qua phần đó.')
    }
    md = md.slice(fm[0].length)
  }
  const h1 = md.match(/^#\s+(.+)$/m)
  const title = opt(meta.title, 200) ?? (h1 ? h1[1].trim() : null) ?? filename.replace(/\.[^.]+$/, '').replace(/[-_]+/g, ' ')
  if (!md.trim()) {
    p.errors.push('File không có nội dung.')
    return
  }
  const plain = format === 'txt' && !/^#{1,6}\s|^\s*[-*]\s/m.test(md)
  p.total = 1
  p.article = {
    title,
    summary: opt(meta.summary ?? meta.description, 500) ?? '',
    category: opt(meta.category, 80) ?? 'Tài liệu của tôi',
    level: opt(meta.level, 40),
    tags: splitTags(meta.tags),
    body: plain ? md.replace(/\r\n/g, '\n').split(/\n{2,}/).join('\n\n') : md,
    position: Number.isFinite(Number(meta.order)) ? Number(meta.order) : 0,
  }
}

function analyzeText(filename: string, content: string, hint: string): Parsed {
  const m = filename.toLowerCase().match(/\.([a-z0-9]+)$/)
  let ext = m ? m[1] : 'txt'
  if (ext === 'yml') ext = 'yaml'
  if (ext === 'markdown') ext = 'md'
  let format = ['csv', 'tsv', 'json', 'yaml', 'md', 'txt'].includes(ext) ? ext : 'txt'
  if (filename === 'dán-văn-bản.txt' && hint !== 'article' && format === 'txt') {
    const first = content.replace(/^\uFEFF/, '').split(/\r?\n/, 1)[0]
    for (const [delimiter, candidate] of [['\t', 'tsv'], [',', 'csv'], [';', 'csv']] as const) {
      const header = parseDelimited(first, delimiter)[0]?.map((name) => COLUMN_ALIASES[name.trim().toLowerCase()]) ?? []
      if (header.includes('front') && header.includes('back')) { format = candidate; break }
    }
  }
  const p: Parsed = { kind: 'article', format, cards: [], questions: [], questionDomain: null, article: null, total: 0, warnings: [], errors: [] }
  if (new TextEncoder().encode(content).byteLength > MAX_BYTES) {
    p.errors.push('File lớn hơn 1 MB. Hãy chia nhỏ file rồi nhập từng phần.')
    return p
  }
  if (!content.trim()) {
    p.errors.push('File trống.')
    return p
  }
  let kind: UploadKind
  if (hint === 'cards' || hint === 'questions' || hint === 'article') kind = hint
  else if (format === 'csv' || format === 'tsv') kind = 'cards'
  else if (format === 'md' || format === 'txt') kind = 'article'
  else {
    try {
      const doc = format === 'json' ? JSON.parse(content) : parseYaml(content)
      kind = Array.isArray(doc?.questions) || (Array.isArray(doc) && doc[0]?.stem) ? 'questions' : 'cards'
    } catch (e) {
      p.errors.push(`Không đọc được file ${format.toUpperCase()}: ${e instanceof Error ? e.message : 'lỗi cú pháp'}`)
      return p
    }
  }
  p.kind = kind
  try {
    if (kind === 'cards') {
      if (format === 'md' || format === 'txt') p.errors.push('Thẻ cần file CSV, TSV, JSON hoặc YAML.')
      else parseCards(content, format, p)
    } else if (kind === 'questions') {
      if (format !== 'json' && format !== 'yaml') p.errors.push('Câu hỏi cần file YAML hoặc JSON.')
      else parseQuestions(content, format, p)
    } else {
      if (format === 'json' || format === 'csv' || format === 'tsv') p.errors.push('Bài đọc cần file Markdown (.md) hoặc văn bản (.txt).')
      else parseArticle(content, filename, format, p)
    }
  } catch (e) {
    p.errors.push(`Không đọc được file ${format.toUpperCase()}: ${e instanceof Error ? e.message : 'lỗi cú pháp'}`)
  }
  return p
}

// ---------- planning against the database ----------

interface Req {
  filename: string
  content: string
  hint: string
  trackId: string
  deckId: string
  newDeck: string
  domain: string
}

function readReq(b: Record<string, unknown>): Req {
  return {
    filename: str(b.filename, 200) || 'dán-văn-bản.txt',
    content: typeof b.content === 'string' ? b.content : '',
    hint: str(b.kind, 20),
    trackId: str(b.track_id),
    deckId: str(b.deck_id),
    newDeck: str(b.new_deck, 120),
    domain: slugify(str(b.domain, 80)),
  }
}

async function existingFronts(env: Env, trackId: string): Promise<Set<string>> {
  const r = await env.DB.prepare('SELECT lower(c.front) AS f FROM cards c JOIN decks d ON d.id = c.deck_id WHERE d.track_id = ?1')
    .bind(trackId)
    .all<{ f: string }>()
  return new Set(r.results.map((x) => x.f))
}

async function trackExists(env: Env, id: string): Promise<boolean> {
  return !!id && !!(await env.DB.prepare('SELECT 1 FROM tracks WHERE id = ?1').bind(id).first())
}

async function preview(env: Env, r: Req): Promise<{ p: Parsed; out: UploadPreview; dupCards: Set<string>; dupStems: Set<string> }> {
  const p = analyzeText(r.filename, r.content, r.hint)
  const dupCards = new Set<string>()
  const dupStems = new Set<string>()
  const needs = {
    track: true,
    deck: p.kind === 'cards' && !p.cards.every((c) => c.deck),
    domain: p.kind === 'questions' && !p.questionDomain,
  }
  let duplicates = 0
  if (!p.errors.length && (await trackExists(env, r.trackId))) {
    if (p.kind === 'cards') {
      const have = await existingFronts(env, r.trackId)
      for (const c of p.cards) if (have.has(c.front.toLowerCase())) (dupCards.add(c.front.toLowerCase()), duplicates++)
    } else if (p.kind === 'questions') {
      const dom = slugify(p.questionDomain ?? r.domain)
      const have = await env.DB.prepare('SELECT lower(stem) AS s FROM questions WHERE track_id = ?1 AND domain = ?2 AND active = 1')
        .bind(r.trackId, dom)
        .all<{ s: string }>()
      const set = new Set(have.results.map((x) => x.s))
      for (const q of p.questions) if (set.has(q.stem.toLowerCase())) (dupStems.add(q.stem.toLowerCase()), duplicates++)
    }
  }
  const valid = p.kind === 'cards' ? p.cards.length - duplicates : p.kind === 'questions' ? p.questions.length - duplicates : p.article ? 1 : 0
  const sample =
    p.kind === 'cards'
      ? p.cards.slice(0, 5).map((c) => ({ title: c.front, detail: c.back.slice(0, 100) }))
      : p.kind === 'questions'
        ? p.questions.slice(0, 4).map((q) => ({ title: q.stem.slice(0, 100), detail: q.type }))
        : p.article
          ? [{ title: p.article.title, detail: `${p.article.category}, ${p.article.body.split(/\s+/).length} từ` }]
          : []
  return {
    p,
    dupCards,
    dupStems,
    out: { kind: p.kind, format: p.format, total: p.total, valid: Math.max(0, valid), duplicates, warnings: p.warnings, errors: p.errors, sample, needs },
  }
}

uploadsApi.post('/uploads/preview', async (c) => {
  const r = readReq(await body(c))
  return c.json((await preview(c.env, r)).out)
})

async function createDeck(env: Env, trackId: string, name: string): Promise<string> {
  const found = await env.DB.prepare('SELECT id FROM decks WHERE track_id = ?1 AND lower(name) = lower(?2)').bind(trackId, name).first<{ id: string }>()
  if (found) return found.id
  const id = uid('d')
  await env.DB.prepare("INSERT INTO decks (id, track_id, name, description, source, created_at) VALUES (?1, ?2, ?3, '', 'user', ?4)").bind(id, trackId, name, Date.now()).run()
  return id
}

uploadsApi.post('/uploads', async (c) => {
  const r = readReq(await body(c))
  const { p, dupCards, dupStems } = await preview(c.env, r)
  if (p.errors.length) throw new HttpError(400, p.errors[0])
  if (!(await trackExists(c.env, r.trackId))) throw new HttpError(400, 'Chọn lộ trình mà nội dung này thuộc về.')
  const now = Date.now()
  const importId = uid('i')
  const counts: ImportRecord['counts'] = {}
  const stmts: D1PreparedStatement[] = []
  const db = c.env.DB

  if (p.kind === 'cards') {
    let defaultDeck = r.deckId
    if (defaultDeck) {
      const d = await db.prepare('SELECT 1 FROM decks WHERE id = ?1 AND track_id = ?2').bind(defaultDeck, r.trackId).first()
      if (!d) throw new HttpError(400, 'Bộ thẻ đã chọn không thuộc lộ trình này.')
    } else if (r.newDeck) defaultDeck = await createDeck(c.env, r.trackId, r.newDeck)
    const deckIds = new Map<string, string>()
    let decksCreated = 0
    const positions = new Map<string, number>()
    let added = 0
    for (const card of p.cards) {
      if (dupCards.has(card.front.toLowerCase())) continue
      let deck = defaultDeck
      if (card.deck) {
        if (!deckIds.has(card.deck.toLowerCase())) {
          const before = await db.prepare('SELECT 1 FROM decks WHERE track_id = ?1 AND lower(name) = lower(?2)').bind(r.trackId, card.deck).first()
          deckIds.set(card.deck.toLowerCase(), await createDeck(c.env, r.trackId, card.deck))
          if (!before) decksCreated++
        }
        deck = deckIds.get(card.deck.toLowerCase())!
      }
      if (!deck) throw new HttpError(400, 'Chọn bộ thẻ để thêm vào, hoặc đặt tên cho bộ thẻ mới.')
      if (!positions.has(deck)) {
        const pos = await db.prepare('SELECT coalesce(max(position), 0) AS p FROM cards WHERE deck_id = ?1').bind(deck).first<{ p: number }>()
        positions.set(deck, pos?.p ?? 0)
      }
      const pos = positions.get(deck)! + 1
      positions.set(deck, pos)
      stmts.push(
        db
          .prepare(
            `INSERT INTO cards (id, deck_id, front, back, reading, han_viet, example, tags, position, source, created_at, import_id)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, 'user', ?10, ?11)`,
          )
          .bind(uid('c'), deck, card.front, card.back, card.reading, card.han_viet, card.example, JSON.stringify(card.tags), pos, now, importId),
      )
      added++
    }
    counts.added = added
    counts.skipped = p.total - added
    if (decksCreated) counts.decks_created = decksCreated
  } else if (p.kind === 'questions') {
    const domain = slugify(p.questionDomain ?? r.domain)
    if (!domain) throw new HttpError(400, 'Nhập tên phần thi (domain) cho các câu hỏi này.')
    let added = 0
    for (const q of p.questions) {
      if (dupStems.has(q.stem.toLowerCase())) continue
      stmts.push(
        db
          .prepare(
            `INSERT INTO questions (id, track_id, domain, type, stem, options, answer, explanation, difficulty, source, created_at, import_id)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, 'user', ?10, ?11)`,
          )
          .bind(uid('q'), r.trackId, domain, q.type, q.stem, q.options ? JSON.stringify(q.options) : null, JSON.stringify(q.answer), q.explanation, q.difficulty, now, importId),
      )
      added++
    }
    counts.added = added
    counts.skipped = p.total - added
  } else if (p.article) {
    const a = p.article
    let base = slugify(a.title.normalize('NFKD').replace(/đ/gi, 'd')) || 'tai-lieu'
    let slug = base
    for (let n = 2; await db.prepare('SELECT 1 FROM articles WHERE id = ?1').bind(`${r.trackId}/${slug}`).first(); n++) slug = `${base}-${n}`
    const minutes = Math.max(1, Math.round(a.body.split(/\s+/).length / 180))
    stmts.push(
      db
        .prepare(
          `INSERT INTO articles (id, track_id, slug, title, summary, category, level, minutes, position, tags, body, source, import_id, created_at, updated_at)
           VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11, 'upload', ?12, ?13, ?13)`,
        )
        .bind(`${r.trackId}/${slug}`, r.trackId, slug, a.title, a.summary, a.category, a.level, minutes, a.position, JSON.stringify(a.tags), a.body, importId, now),
    )
    counts.added = 1
    base = slug
  }

  if ((counts.added ?? 0) === 0) throw new HttpError(400, 'Không có mục nào mới để thêm: tất cả đều trùng với nội dung đã có.')
  // The import row goes first so that every inserted row can point at it.
  await db
    .prepare('INSERT INTO imports (id, filename, kind, format, size, counts, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)')
    .bind(importId, r.filename, p.kind, p.format, new TextEncoder().encode(r.content).byteLength, JSON.stringify(counts), now)
    .run()
  for (let i = 0; i < stmts.length; i += 40) await db.batch(stmts.slice(i, i + 40))
  return c.json({ id: importId, kind: p.kind, counts })
})

uploadsApi.get('/uploads', async (c) => {
  const r = await c.env.DB.prepare('SELECT id, filename, kind, format, size, counts, created_at FROM imports ORDER BY created_at DESC LIMIT 100').all<
    Omit<ImportRecord, 'counts'> & { counts: string }
  >()
  return c.json(r.results.map((x): ImportRecord => ({ ...x, counts: parseJson<ImportRecord['counts']>(x.counts, {}) })))
})

uploadsApi.delete('/uploads/:id', async (c) => {
  const id = c.req.param('id')
  const rec = await c.env.DB.prepare('SELECT kind FROM imports WHERE id = ?1').bind(id).first<{ kind: UploadKind }>()
  if (!rec) return c.json({ ok: true })
  if (rec.kind === 'cards') await c.env.DB.prepare('DELETE FROM cards WHERE import_id = ?1').bind(id).run()
  else if (rec.kind === 'questions') await c.env.DB.prepare('UPDATE questions SET active = 0 WHERE import_id = ?1').bind(id).run()
  else await c.env.DB.prepare('DELETE FROM articles WHERE import_id = ?1').bind(id).run()
  await c.env.DB.prepare('DELETE FROM imports WHERE id = ?1').bind(id).run()
  return c.json({ ok: true })
})
