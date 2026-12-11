import type { AiStatus, AiTestResult } from '../shared/types'
import { type Env, HttpError, dayStart } from './util'

export interface Msg {
  role: 'system' | 'user' | 'assistant'
  content: string
}

interface ProviderDef {
  label: string
  url?: string // OpenAI-compatible chat completions endpoint; absent = Workers AI binding
  envKey?: (e: Env) => string | undefined
  envModel: (e: Env) => string | undefined
  defaultModel: string
  signup: string
}

export const PROVIDERS: Record<string, ProviderDef> = {
  gemini: {
    label: 'Google Gemini',
    url: 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions',
    envKey: (e) => e.GEMINI_API_KEY,
    envModel: (e) => e.GEMINI_MODEL,
    defaultModel: 'gemini-flash-latest',
    signup: 'https://aistudio.google.com/apikey',
  },
  groq: {
    label: 'Groq',
    url: 'https://api.groq.com/openai/v1/chat/completions',
    envKey: (e) => e.GROQ_API_KEY,
    envModel: (e) => e.GROQ_MODEL,
    defaultModel: 'openai/gpt-oss-120b',
    signup: 'https://console.groq.com/keys',
  },
  openrouter: {
    label: 'OpenRouter',
    url: 'https://openrouter.ai/api/v1/chat/completions',
    envKey: (e) => e.OPENROUTER_API_KEY,
    envModel: (e) => e.OPENROUTER_MODEL,
    defaultModel: '',
    signup: 'https://openrouter.ai/settings/keys',
  },
  workers: {
    label: 'Cloudflare Workers AI',
    envModel: (e) => e.WORKERS_AI_MODEL,
    defaultModel: '@cf/google/gemma-4-26b-a4b-it',
    signup: 'https://developers.cloudflare.com/workers-ai/',
  },
}

// ---------- Keys entered in the app: AES-GCM, key derived from APP_TOKEN ----------
const b64 = (u: Uint8Array) => btoa(String.fromCharCode(...u))
const unb64 = (s: string) => Uint8Array.from(atob(s), (ch) => ch.charCodeAt(0))

async function cryptoKey(env: Env): Promise<CryptoKey> {
  if (!env.APP_TOKEN) throw new HttpError(500, 'Máy chủ chưa đặt APP_TOKEN.')
  const raw = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`${env.APP_TOKEN}|learning-os ai keys v1`))
  return crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['encrypt', 'decrypt'])
}

async function encryptSecret(env: Env, plain: string): Promise<string> {
  const iv = crypto.getRandomValues(new Uint8Array(12))
  const ct = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, await cryptoKey(env), new TextEncoder().encode(plain))
  return `${b64(iv)}.${b64(new Uint8Array(ct))}`
}

async function decryptSecret(env: Env, stored: string): Promise<string | null> {
  try {
    const [iv, ct] = stored.split('.')
    const pt = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: unb64(iv) }, await cryptoKey(env), unb64(ct))
    return new TextDecoder().decode(pt)
  } catch {
    return null // APP_TOKEN changed or value corrupted: treat as not set
  }
}

export interface ResolvedProvider {
  id: string
  label: string
  model: string
  configured: boolean
  key: string | null
  key_source: 'env' | 'app' | null
  key_hint: string | null
  signup_url: string
  default_model: string
}

/** Settings rows are prefixed ai_key_/ai_model_; ai_order lists provider ids. */
export async function resolveProviders(env: Env): Promise<ResolvedProvider[]> {
  const rows = await env.DB.prepare("SELECT key, value FROM settings WHERE key LIKE 'ai_%'").all<{ key: string; value: string }>()
  const s = new Map(rows.results.map((r) => [r.key, r.value]))
  const orderStr = s.get('ai_order') || env.AI_PROVIDERS || 'gemini,groq,openrouter,workers'
  const ids = [...new Set([...orderStr.split(',').map((x) => x.trim()), ...Object.keys(PROVIDERS)])].filter((id) => PROVIDERS[id])
  const out: ResolvedProvider[] = []
  for (const id of ids) {
    const def = PROVIDERS[id]
    const model = s.get(`ai_model_${id}`) || def.envModel(env) || def.defaultModel
    let key: string | null = null
    let source: ResolvedProvider['key_source'] = null
    const stored = s.get(`ai_key_${id}`)
    if (stored) {
      key = await decryptSecret(env, stored)
      if (key) source = 'app'
    }
    const envKey = def.envKey?.(env)
    if (!key && envKey) {
      key = envKey
      source = 'env'
    }
    const configured = id === 'workers' ? !!env.AI && !!model : !!key && !!model
    out.push({
      id,
      label: def.label,
      model,
      configured,
      key,
      key_source: source,
      key_hint: key ? `…${key.slice(-4)}` : null,
      signup_url: def.signup,
      default_model: def.defaultModel,
    })
  }
  return out
}

export async function aiStatus(env: Env): Promise<AiStatus> {
  const r = await env.DB.prepare('SELECT count(*) AS n, sum(ok = 0) AS err FROM ai_log WHERE created_at >= ?1')
    .bind(dayStart(env))
    .first<{ n: number; err: number | null }>()
  const providers = (await resolveProviders(env)).map(({ key: _key, ...p }) => p)
  return { providers, calls_today: r?.n ?? 0, errors_today: r?.err ?? 0, workers_available: !!env.AI }
}

export async function saveProvider(env: Env, id: string, b: Record<string, unknown>) {
  if (!PROVIDERS[id]) throw new HttpError(404, 'Không có nhà cung cấp AI này.')
  const stmts: D1PreparedStatement[] = []
  const put = (k: string, v: string) =>
    stmts.push(env.DB.prepare('INSERT INTO settings (key, value) VALUES (?1, ?2) ON CONFLICT(key) DO UPDATE SET value = ?2').bind(k, v))
  if (typeof b.api_key === 'string' && b.api_key.trim()) {
    if (id === 'workers') throw new HttpError(400, 'Workers AI không cần key.')
    const key = b.api_key.trim()
    if (key.length < 10 || key.length > 400 || /\s/.test(key)) throw new HttpError(400, 'Key không hợp lệ: kiểm tra lại, key không chứa dấu cách.')
    put(`ai_key_${id}`, await encryptSecret(env, key))
  }
  if (b.clear_key === true) stmts.push(env.DB.prepare('DELETE FROM settings WHERE key = ?1').bind(`ai_key_${id}`))
  if (typeof b.model === 'string') {
    const m = b.model.trim().slice(0, 200)
    if (m) put(`ai_model_${id}`, m)
    else stmts.push(env.DB.prepare('DELETE FROM settings WHERE key = ?1').bind(`ai_model_${id}`))
  }
  if (stmts.length) await env.DB.batch(stmts)
}

export async function saveOrder(env: Env, order: unknown) {
  if (!Array.isArray(order)) throw new HttpError(400, 'order phải là danh sách mã nhà cung cấp.')
  const ids = order.filter((x): x is string => typeof x === 'string' && !!PROVIDERS[x])
  await env.DB.prepare("INSERT INTO settings (key, value) VALUES ('ai_order', ?1) ON CONFLICT(key) DO UPDATE SET value = ?1")
    .bind(ids.join(','))
    .run()
}

/** One short call to check that a provider's key and model work. */
export async function testProvider(env: Env, id: string): Promise<AiTestResult> {
  const p = (await resolveProviders(env)).find((x) => x.id === id)
  if (!p) throw new HttpError(404, 'Không có nhà cung cấp AI này.')
  if (!p.configured)
    return { ok: false, ms: 0, model: p.model, error: id === 'workers' ? 'Workers AI chỉ có khi app chạy trên Cloudflare.' : 'Chưa có key hoặc model.' }
  const t0 = Date.now()
  try {
    const reply = stripThinking(await callProvider(env, p, [{ role: 'user', content: 'Reply with exactly: OK' }], 512, 0))
    await log(env, 'test', p.id, p.model, true, Date.now() - t0)
    return { ok: true, ms: Date.now() - t0, model: p.model, reply: reply.slice(0, 80) }
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e)
    await log(env, 'test', p.id, p.model, false, Date.now() - t0, msg)
    return { ok: false, ms: Date.now() - t0, model: p.model, error: msg.slice(0, 300) }
  }
}

async function callProvider(env: Env, p: ResolvedProvider, messages: Msg[], maxTokens: number, temperature: number, deadlineAt?: number): Promise<string> {
  const def = PROVIDERS[p.id]
  const timeout = Math.min(60_000, Math.max(1, (deadlineAt ?? Date.now() + 60_000) - Date.now()))
  if (def.url) return callOpenAi(def.url, p.key!, p.model, messages, maxTokens, temperature, timeout)
  if (!deadlineAt) return callWorkers(env, p.model, messages, maxTokens, temperature)
  let timer: ReturnType<typeof setTimeout> | undefined
  try {
    return await Promise.race([callWorkers(env, p.model, messages, maxTokens, temperature), new Promise<never>((_, reject) => {
      timer = setTimeout(() => reject(new ProviderError('timeout', 'timeout', false)), timeout)
    })])
  } finally { if (timer) clearTimeout(timer) }
}

/** Local mode is explicit: no cloud fallback and no user-supplied destination. */
export async function completeLocal(env: Env, messages: Msg[], deadlineAt: number): Promise<string> {
  if (!env.LOCAL_AI_URL || !env.LOCAL_AI_MODEL) throw new HttpError(503, 'Chưa cấu hình LLM local. Cần LOCAL_AI_URL và LOCAL_AI_MODEL ở backend.')
  let url: URL
  try { url = new URL(env.LOCAL_AI_URL) } catch { throw new HttpError(503, 'LOCAL_AI_URL không hợp lệ.') }
  if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password) throw new HttpError(503, 'LOCAL_AI_URL không hợp lệ.')
  const remaining = deadlineAt - Date.now()
  if (remaining <= 0) throw new HttpError(504, 'Đã hết thời gian xử lý.')
  try {
    return stripThinking(await callOpenAi(url.href, env.LOCAL_AI_KEY ?? 'ollama', env.LOCAL_AI_MODEL, messages, 1200, 0.2, Math.min(60_000, remaining)))
  } catch (e) {
    const pe = providerError(e)
    // Never expose the configured endpoint, its response body, or credential.
    throw new HttpError(pe.kind === 'timeout' ? 504 : 502, 'LLM local chưa trả lời được. Kiểm tra backend và model; không chuyển sang cloud.')
  }
}

class ProviderError extends Error {
  constructor(
    message: string,
    readonly kind: 'rate_limit' | 'timeout' | 'unavailable' | 'bad_response' | 'auth' | 'unknown',
    readonly retryable: boolean,
  ) {
    super(message)
  }
}

function providerError(e: unknown): ProviderError {
  if (e instanceof ProviderError) return e
  if (e instanceof Error && (e.name === 'TimeoutError' || /timeout|timed out|abort/i.test(e.message))) return new ProviderError('timeout', 'timeout', true)
  return new ProviderError(e instanceof Error ? e.message : String(e), 'unknown', false)
}

const wait = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms))

async function callWithRetry(env: Env, p: ResolvedProvider, messages: Msg[], maxTokens: number, temperature: number, deadlineAt?: number): Promise<string> {
  let last: ProviderError | undefined
  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      if (deadlineAt && Date.now() >= deadlineAt) throw new ProviderError('timeout', 'timeout', false)
      return await callProvider(env, p, messages, maxTokens, temperature, deadlineAt)
    } catch (e) {
      last = providerError(e)
      if (!last.retryable || attempt === 1) throw last
      await wait(250 * (attempt + 1))
    }
  }
  throw last ?? new ProviderError('provider failed', 'unknown', false)
}

function stripThinking(s: string): string {
  return s.replace(/<think>[\s\S]*?<\/think>/g, '').trim()
}

async function callOpenAi(url: string, key: string, model: string, messages: Msg[], maxTokens: number, temperature: number, timeoutMs = 60_000): Promise<string> {
  let res: Response
  try {
    res = await fetch(url, {
      method: 'POST',
      headers: { 'content-type': 'application/json', authorization: `Bearer ${key}` },
      body: JSON.stringify({ model, messages, max_tokens: maxTokens, temperature }),
      signal: AbortSignal.timeout(Math.max(1, timeoutMs)),
    })
  } catch (e) {
    throw providerError(e)
  }
  const text = await res.text()
  if (!res.ok) {
    const kind = res.status === 429 ? 'rate_limit' : res.status === 401 || res.status === 403 ? 'auth' : res.status >= 500 || res.status === 408 ? 'unavailable' : 'bad_response'
    throw new ProviderError(`HTTP ${res.status}: ${text.slice(0, 300)}`, kind, kind === 'rate_limit' || kind === 'unavailable')
  }
  let data: { choices?: { message?: { content?: string } }[] }
  try {
    data = JSON.parse(text) as { choices?: { message?: { content?: string } }[] }
  } catch {
    throw new ProviderError('invalid JSON response', 'bad_response', false)
  }
  const content = data.choices?.[0]?.message?.content
  if (!content) throw new ProviderError('empty response', 'bad_response', false)
  return content
}

async function callWorkers(env: Env, model: string, messages: Msg[], maxTokens: number, temperature: number): Promise<string> {
  if (!env.AI) throw new Error('Không có binding AI')
  // Qwen3 is a reasoning model; the /no_think switch keeps answers short and fast.
  const msgs = model.includes('qwen3')
    ? messages.map((m, i) => (i === messages.length - 1 && m.role === 'user' ? { ...m, content: `${m.content} /no_think` } : m))
    : messages
  const out = (await env.AI.run(model, { messages: msgs, max_tokens: maxTokens, temperature })) as {
    response?: unknown
    choices?: { message?: { content?: string } }[]
  }
  const content =
    typeof out?.response === 'string'
      ? out.response
      : out?.response != null
        ? JSON.stringify(out.response)
        : out?.choices?.[0]?.message?.content
  if (!content) throw new Error('Phản hồi rỗng')
  return content
}

/** Operator-pinned reviewer transport: deliberately bypasses editable provider settings. */
export async function operatorWorkersText(env: Env, model: string, messages: Msg[]) {
  return stripThinking(await callWorkers(env, model, messages, 500, 0))
}

async function log(env: Env, task: string, provider: string, model: string, ok: boolean, ms: number, error?: string) {
  await env.DB.prepare('INSERT INTO ai_log (task, provider, model, ok, ms, error, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)')
    .bind(task, provider, model, ok ? 1 : 0, ms, error?.slice(0, 500) ?? null, Date.now())
    .run()
}

/**
 * Call providers in order until one returns text that `parse` accepts.
 * A provider that errors or returns unparseable output is logged and skipped.
 */
export async function complete<T>(
  env: Env,
  task: string,
  messages: Msg[],
  parse: (text: string) => T,
  opts: { maxTokens?: number; temperature?: number; deadlineAt?: number } = {},
): Promise<T & { _provider?: string; _model?: string; _latency_ms?: number }> {
  const maxTokens = opts.maxTokens ?? 2048
  const temperature = opts.temperature ?? 0.4
  const errors: string[] = []
  const kinds = new Set<ProviderError['kind']>()
  for (const p of await resolveProviders(env)) {
    if (!p.configured) continue
    if (opts.deadlineAt && Date.now() >= opts.deadlineAt) break
    const t0 = Date.now()
    try {
      const raw = await callWithRetry(env, p, messages, maxTokens, temperature, opts.deadlineAt)
      const value = parse(stripThinking(raw))
      const elapsed = Date.now() - t0
      await log(env, task, p.id, p.model, true, elapsed)
      return Object.assign(value as object, { _provider: p.id, _model: p.model, _latency_ms: elapsed }) as T & { _provider?: string; _model?: string; _latency_ms?: number }
    } catch (e) {
      const pe = providerError(e)
      kinds.add(pe.kind)
      const msg = pe.message
      errors.push(`${p.id}: ${msg.slice(0, 160)}`)
      await log(env, task, p.id, p.model, false, Date.now() - t0, msg)
    }
  }
  if (opts.deadlineAt && Date.now() >= opts.deadlineAt) throw new HttpError(504, 'AI đã hết thời gian xử lý. Thử câu hỏi cụ thể hơn.')
  if (!errors.length) throw new HttpError(503, 'Chưa có nhà cung cấp AI nào dùng được. Vào Cài đặt, dán key miễn phí của Gemini hoặc Groq rồi bấm Kiểm tra.')
  const status = kinds.size === 1 && kinds.has('timeout') ? 504 : kinds.size === 1 && kinds.has('rate_limit') ? 429 : kinds.has('unavailable') || kinds.has('rate_limit') ? 503 : 502
  const message = status === 504 ? 'AI phản hồi quá lâu. Thử lại sau.' : status === 429 ? 'Nhà cung cấp AI đang giới hạn lượt gọi. Thử lại sau ít phút.' : 'Các nhà cung cấp AI hiện chưa trả lời được. Thử lại sau.'
  throw new HttpError(status, message)
}

/** Extract the first JSON object/array from model output (handles ``` fences and chatter). */
export function extractJson(text: string): unknown {
  const fence = text.match(/```(?:json)?\s*([\s\S]*?)(?:```|$)/i)
  const body = fence ? fence[1] : text
  const starts = [body.indexOf('{'), body.indexOf('[')].filter((i) => i >= 0)
  if (!starts.length) throw new Error('Không thấy JSON trong phản hồi')
  const start = Math.min(...starts)
  const end = Math.max(body.lastIndexOf('}'), body.lastIndexOf(']'))
  if (end > start) {
    try {
      return JSON.parse(body.slice(start, end + 1))
    } catch {
      // fall through to salvage
    }
  }
  const items = salvageObjects(body.slice(start))
  if (!items.length) throw new Error('JSON hỏng, không cứu được mục nào')
  return items
}

/**
 * Small free models sometimes emit one broken item (an unescaped quote) or stop mid-array.
 * Collect every innermost-list object `{...}` that parses on its own and drop the rest.
 */
function salvageObjects(s: string): unknown[] {
  const out: unknown[] = []
  // Skip a wrapper object such as {"cards": [ ... ]}: start scanning inside the first array.
  const arr = s.indexOf('[')
  let i = arr >= 0 ? arr + 1 : 0
  while (i < s.length) {
    const open = s.indexOf('{', i)
    if (open < 0) break
    let depth = 0
    let inStr = false
    let esc = false
    let close = -1
    for (let j = open; j < s.length; j++) {
      const ch = s[j]
      if (inStr) {
        if (esc) esc = false
        else if (ch === '\\') esc = true
        else if (ch === '"') inStr = false
        continue
      }
      if (ch === '"') inStr = true
      else if (ch === '{') depth++
      else if (ch === '}' && --depth === 0) {
        close = j
        break
      }
    }
    if (close < 0) break
    try {
      out.push(JSON.parse(s.slice(open, close + 1)))
    } catch {
      // broken item: skip it
    }
    i = close + 1
  }
  return out
}

export const asText = (text: string) => {
  if (!text.trim()) throw new Error('Phản hồi rỗng')
  return { text: text.trim() }
}

// ---------- Task prompts ----------

export const SYSTEM_TUTOR =
  'You are a rigorous, friendly tutor for a Vietnamese adult learner (a data engineer). ' +
  'Be factually precise. If you are not sure about a fact, say so instead of guessing. ' +
  'Explanations must be written in Vietnamese unless asked otherwise.'

export interface TrackCtx {
  id: string
  kind: string
  name: string
  description: string
  lang: string | null
}

export interface GenCard {
  front: string
  back: string
  reading: string | null
  han_viet: string | null
  example: string | null
  tags: string[]
}

const CARD_BATCH = 8

/**
 * Free models break JSON on long outputs, so ask for at most CARD_BATCH cards per call.
 * Batches run in parallel (Workers AI is slow); each gets a different slice of the topic, then duplicates are dropped.
 */
export async function generateCards(
  env: Env,
  a: { track: TrackCtx; deckName: string; topic: string; notes: string; count: number; existing: string[] },
): Promise<GenCard[]> {
  const n = Math.ceil(a.count / CARD_BATCH)
  const topic = a.topic || '(continue the deck at a sensible next step)'
  const results = await Promise.allSettled(
    Array.from({ length: n }, (_, i) =>
      generateCardBatch(env, {
        ...a,
        count: Math.min(CARD_BATCH, a.count - i * CARD_BATCH),
        topic: n > 1 ? `${topic} (part ${i + 1} of ${n}: split the topic into ${n} distinct sub-areas and cover only sub-area ${i + 1})` : topic,
      }),
    ),
  )
  const seen = new Set(a.existing.map((f) => f.toLowerCase()))
  const all: GenCard[] = []
  for (const r of results) {
    if (r.status !== 'fulfilled') continue
    for (const c of r.value) {
      const k = c.front.toLowerCase()
      if (seen.has(k)) continue
      seen.add(k)
      all.push(c)
    }
  }
  if (!all.length) {
    const failed = results.find((r): r is PromiseRejectedResult => r.status === 'rejected')
    throw failed?.reason ?? new HttpError(502, 'AI không soạn được thẻ mới nào (có thể trùng hết với thẻ đã có). Thử chủ đề khác.')
  }
  return all.slice(0, a.count)
}

async function generateCardBatch(
  env: Env,
  a: { track: TrackCtx; deckName: string; topic: string; notes: string; count: number; existing: string[] },
): Promise<GenCard[]> {
  const langHint =
    a.track.kind === 'language'
      ? `This is a ${a.track.lang ?? 'language'} course. front = the target-language word/phrase (French nouns with article; Chinese in simplified hanzi). ` +
        'back = Vietnamese meaning (+ part of speech). ' +
        'reading = IPA for English/French, pinyin with tone marks for Chinese. ' +
        'han_viet = for Chinese only, the Sino-Vietnamese reading in UPPERCASE (e.g. "HỌC SINH"), otherwise null; do NOT put it in back. ' +
        'example = one natural target-language sentence followed by its Vietnamese translation in parentheses (Chinese: hanzi, then pinyin, then Vietnamese).'
      : 'front = a precise question or term. back = a concise, correct answer (technical terms in English, explanation may be Vietnamese). ' +
        'reading = null. example = a short concrete example or scenario, or null.'
  const user = [
    `Course: ${a.track.name} — ${a.track.description}`,
    `Deck: ${a.deckName}`,
    `Topic: ${a.topic || '(continue the deck at a sensible next step)'}`,
    a.notes ? `Learner notes to turn into cards:\n"""${a.notes.slice(0, 6000)}"""` : '',
    `Create ${a.count} NEW flashcards. ${langHint}`,
    a.existing.length ? `Do NOT duplicate these existing fronts: ${a.existing.slice(0, 200).join(' | ')}` : '',
    'Return ONLY JSON: {"cards":[{"front":"","back":"","reading":null,"han_viet":null,"example":null,"tags":[]}]}',
  ]
    .filter(Boolean)
    .join('\n\n')

  const out = await complete(
    env,
    'cards',
    [
      { role: 'system', content: SYSTEM_TUTOR },
      { role: 'user', content: user },
    ],
    (text) => {
      const j = extractJson(text) as { cards?: unknown } | unknown[]
      const list = Array.isArray(j) ? j : (j as { cards?: unknown }).cards
      if (!Array.isArray(list)) throw new Error('Thiếu mảng cards')
      const seen = new Set(a.existing.map((s) => s.toLowerCase()))
      const cards: GenCard[] = []
      for (const c of list as Record<string, unknown>[]) {
        const front = typeof c.front === 'string' ? c.front.trim() : ''
        const back = typeof c.back === 'string' ? c.back.trim() : ''
        if (!front || !back || seen.has(front.toLowerCase())) continue
        seen.add(front.toLowerCase())
        cards.push({
          front: front.slice(0, 500),
          back: back.slice(0, 2000),
          reading: typeof c.reading === 'string' && c.reading.trim() ? c.reading.trim().slice(0, 300) : null,
          han_viet: typeof c.han_viet === 'string' && c.han_viet.trim() ? c.han_viet.trim().toUpperCase().slice(0, 200) : null,
          example: typeof c.example === 'string' && c.example.trim() ? c.example.trim().slice(0, 1000) : null,
          tags: Array.isArray(c.tags) ? c.tags.filter((t): t is string => typeof t === 'string').slice(0, 8) : [],
        })
      }
      if (!cards.length) throw new Error('Không có thẻ hợp lệ')
      return { cards }
    },
    { maxTokens: 3000, temperature: 0.5 },
  )
  return out.cards.slice(0, a.count)
}

export interface GenQuestion {
  type: 'single' | 'multi' | 'text'
  stem: string
  options: string[] | null
  answer: number | number[] | string[]
  explanation: string
  difficulty: number
}

export async function generateQuestions(
  env: Env,
  a: { track: TrackCtx; domain: { id: string; name: string }; count: number; difficulty: number; topic: string; existing: string[] },
): Promise<GenQuestion[]> {
  const allowText = a.track.kind === 'language'
  const level = ['', 'easy (recall)', 'medium (application)', 'hard (scenario / multi-step reasoning)'][a.difficulty] ?? 'medium'
  const user = [
    `Course: ${a.track.name} — ${a.track.description}`,
    `Exam domain: ${a.domain.name}`,
    a.topic ? `Focus: ${a.topic}` : '',
    `Write ${a.count} ORIGINAL exam-style questions, difficulty: ${level}.`,
    a.track.kind === 'cert'
      ? 'Mirror the style of the real certification (scenario-based, 4 options, one best answer) but never reproduce leaked exam items. Base every answer on documented product behaviour.'
      : '',
    `Types allowed: "single" (exactly 4 options, answer = 0-based index), "multi" (4-5 options, answer = array of 2+ indices)` +
      (allowText ? ', "text" (fill-in, answer = array of all accepted spellings).' : '.'),
    'Vary the position of the correct option. Distractors must be plausible but clearly wrong to an expert.',
    'explanation: Vietnamese, 1-3 sentences: why the answer is right and why the strongest distractor is wrong.',
    a.existing.length ? `Avoid duplicating these existing questions: ${a.existing.slice(0, 60).map((s) => s.slice(0, 90)).join(' | ')}` : '',
    'Return ONLY JSON: {"questions":[{"type":"single","stem":"","options":["","","",""],"answer":0,"explanation":"","difficulty":2}]}',
  ]
    .filter(Boolean)
    .join('\n\n')

  const out = await complete(
    env,
    'questions',
    [
      { role: 'system', content: SYSTEM_TUTOR },
      { role: 'user', content: user },
    ],
    (text) => {
      const j = extractJson(text) as { questions?: unknown } | unknown[]
      const list = Array.isArray(j) ? j : (j as { questions?: unknown }).questions
      if (!Array.isArray(list)) throw new Error('Thiếu mảng questions')
      const questions: GenQuestion[] = []
      for (const q of list as Record<string, unknown>[]) {
        const v = validateQuestion(q, allowText)
        if (v) questions.push({ ...v, difficulty: a.difficulty })
      }
      if (!questions.length) throw new Error('Không có câu hỏi hợp lệ')
      return { questions }
    },
    { maxTokens: 6000, temperature: 0.6 },
  )
  return out.questions.slice(0, a.count)
}

export function validateQuestion(q: Record<string, unknown>, allowText: boolean): Omit<GenQuestion, 'difficulty'> | null {
  const stem = typeof q.stem === 'string' ? q.stem.trim() : ''
  const explanation = typeof q.explanation === 'string' ? q.explanation.trim() : ''
  if (!stem) return null
  if (q.type === 'single' || q.type === 'multi') {
    if (!Array.isArray(q.options)) return null
    const options = q.options.filter((o): o is string => typeof o === 'string' && !!o.trim()).map((o) => o.trim())
    if (options.length < 2 || options.length !== q.options.length || new Set(options).size !== options.length) return null
    if (q.type === 'single') {
      const a = Number(q.answer)
      if (!Number.isInteger(a) || a < 0 || a >= options.length) return null
      return { type: 'single', stem, options, answer: a, explanation }
    }
    if (!Array.isArray(q.answer)) return null
    const ans = [...new Set(q.answer.map(Number))].sort((x, y) => x - y)
    if (ans.length < 1 || ans.some((x) => !Number.isInteger(x) || x < 0 || x >= options.length)) return null
    return { type: 'multi', stem, options, answer: ans, explanation }
  }
  if (q.type === 'text' && allowText) {
    const ans = (Array.isArray(q.answer) ? q.answer : [q.answer]).filter((x): x is string => typeof x === 'string' && !!x.trim())
    if (!ans.length) return null
    return { type: 'text', stem, options: null, answer: ans.map((s) => s.trim()), explanation }
  }
  return null
}

export async function explain(env: Env, context: string, question: string): Promise<string> {
  const out = await complete(
    env,
    'explain',
    [
      { role: 'system', content: SYSTEM_TUTOR + ' Use short Markdown (lists, bold, code where useful). Max ~250 words.' },
      { role: 'user', content: `${context}\n\n${question || 'Giải thích giúp mình nội dung này, kèm mẹo nhớ và 1–2 ví dụ.'}` },
    ],
    asText,
    { maxTokens: 1500, temperature: 0.3 },
  )
  return out.text
}

export async function judgeText(
  env: Env,
  a: { stem: string; accepted: string[]; response: string; trackName: string },
): Promise<{ correct: boolean; feedback: string }> {
  return complete(
    env,
    'judge',
    [
      { role: 'system', content: SYSTEM_TUTOR + ' You grade fill-in answers strictly but fairly.' },
      {
        role: 'user',
        content:
          `Course: ${a.trackName}\nQuestion: ${a.stem}\nReference answers: ${a.accepted.join(' | ')}\nLearner answer: ${a.response}\n\n` +
          'Is the learner answer correct (same meaning AND grammatically/orthographically acceptable for this question)? ' +
          'Minor accent or tone-mark omissions are NOT acceptable in language courses. ' +
          'Return ONLY JSON: {"correct":true|false,"feedback":"<Vietnamese, 1 sentence>"}',
      },
    ],
    (text) => {
      const j = extractJson(text) as { correct?: unknown; feedback?: unknown }
      if (typeof j.correct !== 'boolean') throw new Error('Thiếu trường correct')
      return { correct: j.correct, feedback: typeof j.feedback === 'string' ? j.feedback : '' }
    },
    { maxTokens: 400, temperature: 0 },
  )
}

export async function gradeEssay(
  env: Env,
  a: { stem: string; rubric: string; response: string; trackName: string },
): Promise<{ score: number; feedback: string }> {
  return complete(
    env,
    'essay',
    [
      { role: 'system', content: SYSTEM_TUTOR + ' You are an experienced examiner. Grade honestly; do not inflate scores.' },
      {
        role: 'user',
        content:
          `Course: ${a.trackName}\nTask: ${a.stem}\nRubric: ${a.rubric}\n\nLearner response:\n"""${a.response.slice(0, 8000)}"""\n\n` +
          'The provided rubric is authoritative. Return an internal score from 0 to 10. If the rubric has four criteria scored 0-2 (total 0-8), score each criterion first and multiply the total by 1.25. Never convert this score to an official IELTS band. ' +
          'Feedback in Vietnamese Markdown: show each rubric criterion with its score and evidence from this response; then 1) điểm mạnh, 2) lỗi cụ thể kèm bản sửa (chỉ trích câu thực sự có trong bài), 3) một việc cần làm khi viết lại. If a claim cannot be supported by the response, say so. ' +
          'Return ONLY JSON: {"score":<0-10 number>,"feedback":"<markdown>"}',
      },
    ],
    (text) => {
      const j = extractJson(text) as { score?: unknown; feedback?: unknown }
      const score = Number(j.score)
      if (!Number.isFinite(score) || score < 0 || score > 10) throw new Error('Điểm không hợp lệ')
      return { score, feedback: typeof j.feedback === 'string' ? j.feedback : '' }
    },
    { maxTokens: 2500, temperature: 0.2 },
  )
}
