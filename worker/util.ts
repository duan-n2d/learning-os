import type { Settings } from '../shared/types'
import type { KnowledgeQueueMessage } from '../shared/knowledge'

export interface Env {
  DB: D1Database
  D1_WRITE_MODE?: 'normal' | 'read-only'
  D1_BACKGROUND_PAUSED?: string
  CF_ACCOUNT_ID?: string
  CF_D1_ANALYTICS_TOKEN?: string
  D1_DAILY_READ_LIMIT?: string
  D1_DAILY_WRITE_LIMIT?: string
  AI?: { run(model: string, input: unknown): Promise<unknown> }
  ASSETS: Fetcher
  APP_TOKEN?: string
  AI_PROVIDERS?: string
  GEMINI_API_KEY?: string
  GEMINI_MODEL?: string
  GROQ_API_KEY?: string
  GROQ_MODEL?: string
  OPENROUTER_API_KEY?: string
  OPENROUTER_MODEL?: string
  WORKERS_AI_MODEL?: string
  // Operator-controlled endpoint only; never accepted from a browser request.
  LOCAL_AI_URL?: string
  LOCAL_AI_MODEL?: string
  LOCAL_AI_KEY?: string
  KNOWLEDGE_QUEUE?: Queue<KnowledgeQueueMessage>
  KNOWLEDGE_IMPORT_HOSTS?: string
  KNOWLEDGE_IMAGE_HOSTS?: string
  KNOWLEDGE_BLOCKED_HOSTS?: string
  KNOWLEDGE_CONTENT_POLICY?: 'enforce' | 'off'
  KNOWLEDGE_WRITE_LIMITS?: 'off'
  CONTENT_REVIEW_SECRET?: string
  CONTENT_REVIEW_MODEL?: string
  CONTENT_REVIEW_LOCAL_MODEL?: string
  KNOWLEDGE_VECTORS?: Vectorize
  KNOWLEDGE_VECTOR_NAMESPACE?: string
  TZ_OFFSET_MIN?: string
}

export class HttpError extends Error {
  constructor(public status: number, message: string) {
    super(message)
  }
}

/** Rejected over-limit requests never keep incrementing D1 counters. */
export async function consumeQuota(env: Env, prefix: string, perMinute: number, perDay: number, now = Date.now()) {
  const keys = [`${prefix}m:${Math.floor(now / 60000)}`, `${prefix}d:${dayStart(env, now)}`]
  const limits = [perMinute, perDay]
  const message = `Giới hạn ${perMinute} lượt/phút và ${perDay} lượt/ngày. Thử lại sau.`
  const rows = (await env.DB.prepare('SELECT bucket,requests FROM chat_rate_limits WHERE bucket IN (?1,?2)').bind(...keys).all<{ bucket: string; requests: number }>()).results
  if (rows.some((r) => r.requests >= limits[keys.indexOf(r.bucket)])) throw new HttpError(429, message)
  const statements = keys.map((key, i) => env.DB.prepare(`INSERT INTO chat_rate_limits(bucket,requests,updated_at) VALUES(?1,1,?2)
    ON CONFLICT(bucket) DO UPDATE SET requests=requests+1,updated_at=excluded.updated_at WHERE requests<?3`).bind(key, now, limits[i]))
  statements.push(env.DB.prepare('DELETE FROM chat_rate_limits WHERE bucket IN (SELECT bucket FROM chat_rate_limits WHERE updated_at<?1 LIMIT 20)').bind(now - 2 * DAY_MS))
  const results = await env.DB.batch(statements)
  if (results.slice(0, 2).some((r) => r.meta.changes !== 1)) throw new HttpError(429, message)
}

export const DAY_MS = 86_400_000

export function uid(prefix: string): string {
  return `${prefix}_${crypto.randomUUID().replace(/-/g, '').slice(0, 16)}`
}

export function tzOffsetMs(env: Env): number {
  const n = Number(env.TZ_OFFSET_MIN ?? 420)
  return (Number.isFinite(n) ? n : 420) * 60_000
}

/** YYYY-MM-DD in the learner's time zone. */
export function dayKey(ms: number, env: Env): string {
  return new Date(ms + tzOffsetMs(env)).toISOString().slice(0, 10)
}

/** UTC ms of local midnight for the day containing `ms`. */
export function dayStart(env: Env, ms = Date.now()): number {
  const off = tzOffsetMs(env)
  const local = ms + off
  return local - (((local % DAY_MS) + DAY_MS) % DAY_MS) - off
}

export function parseJson<T>(s: string | null | undefined, fallback: T): T {
  if (s == null) return fallback
  try {
    return JSON.parse(s) as T
  } catch {
    return fallback
  }
}

export function shuffle<T>(arr: T[]): T[] {
  const a = arr.slice()
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

export function clampInt(v: unknown, min: number, max: number, dflt: number): number {
  const n = Math.round(Number(v))
  if (!Number.isFinite(n)) return dflt
  return Math.min(max, Math.max(min, n))
}

export function str(v: unknown, max = 20_000): string {
  return typeof v === 'string' ? v.trim().slice(0, max) : ''
}

export function optStr(v: unknown, max = 2_000): string | null {
  const s = str(v, max)
  return s ? s : null
}

export function slug(s: string): string {
  return s
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 40)
}

export async function getSettings(env: Env): Promise<Settings> {
  const rows = await env.DB.prepare('SELECT key, value FROM settings').all<{ key: string; value: string }>()
  const m = new Map(rows.results.map((r) => [r.key, r.value]))
  return {
    new_per_day: clampInt(m.get('new_per_day'), 0, 500, 20),
    desired_retention: Math.min(0.97, Math.max(0.7, Number(m.get('desired_retention') ?? 0.9) || 0.9)),
    session_minutes: clampInt(m.get('session_minutes'), 5, 180, 25),
    theme: (['system', 'light', 'dark'] as const).find((t) => t === m.get('theme')) ?? 'system',
  }
}
