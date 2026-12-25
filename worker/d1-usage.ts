import { Hono } from 'hono'
import type { Env } from './util'

import type { D1Usage } from '../shared/d1-usage'
type Entry = { day: string; value?: D1Usage; expires: number; pending?: Promise<D1Usage> }
const cache = new WeakMap<object, Entry>()
const alertState = new WeakMap<object, { day: string; level: D1Usage['level'] }>()
export const d1UsageApi = new Hono<{ Bindings: Env }>()
const cap = (value: string | undefined, fallback: number) => value && /^\d+$/.test(value) && Number.isSafeInteger(Number(value)) && Number(value) > 0 ? Number(value) : fallback
export function usageLevel(reads: number, writes: number, readLimit: number, writeLimit: number): D1Usage['level'] {
  const ratio = Math.max(reads / readLimit, writes / writeLimit)
  return ratio >= 1 ? 'exceeded' : ratio >= .95 ? 'critical' : ratio >= .8 ? 'warning' : 'normal'
}
const alertRank: Record<D1Usage['level'], number> = { unknown: 0, normal: 0, warning: 1, critical: 2, exceeded: 3 }
/** Deduplicate server alert logs within a warm Worker isolate as usage rises during a UTC day. */
export function shouldLogD1UsageAlert(db: object, usage: D1Usage): boolean {
  if (usage.status !== 'ok' || alertRank[usage.level] < 1) return false
  const previous = alertState.get(db)
  if (previous?.day === usage.day && alertRank[usage.level] <= alertRank[previous.level]) return false
  alertState.set(db, { day: usage.day, level: usage.level })
  return true
}
export async function d1Usage(env: Env, now = Date.now()): Promise<D1Usage> {
  const day = new Date(now).toISOString().slice(0, 10)
  const empty: D1Usage = { status: 'unavailable', day, checked_at: null, stale: false, reads: null, writes: null,
    read_limit: cap(env.D1_DAILY_READ_LIMIT, 5_000_000), write_limit: cap(env.D1_DAILY_WRITE_LIMIT, 100_000), level: 'unknown',
    reset_at: new Date((Math.floor(now / 86_400_000) + 1) * 86_400_000).toISOString() }
  if (!env.CF_D1_ANALYTICS_TOKEN || !env.CF_ACCOUNT_ID) return { ...empty, status: 'unconfigured' }
  let entry = cache.get(env.DB)
  if (entry?.value?.day === day && entry.expires > now) return entry.value
  if (entry?.day === day && entry.pending) return entry.pending
  const previous = entry?.value?.day === day ? entry.value : undefined
  entry = { day, expires: 0 }; cache.set(env.DB, entry)
  const target = entry
  target.pending = (async () => {
    const controller = new AbortController(), timer = setTimeout(() => controller.abort(), 5000)
    try {
      const response = await fetch('https://api.cloudflare.com/client/v4/graphql', { method: 'POST', signal: controller.signal,
        headers: { Authorization: `Bearer ${env.CF_D1_ANALYTICS_TOKEN}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: 'query($accountTag:string!,$day:Date!){viewer{accounts(filter:{accountTag:$accountTag}){d1AnalyticsAdaptiveGroups(limit:10000,filter:{date_geq:$day,date_leq:$day}){sum{rowsRead rowsWritten}}}}}', variables: { accountTag: env.CF_ACCOUNT_ID, day } }) })
      if (!response.ok) throw Error('analytics unavailable')
      const data = await response.json() as { errors?: unknown[]; data?: { viewer?: { accounts?: { d1AnalyticsAdaptiveGroups?: { sum?: { rowsRead: number; rowsWritten: number } }[] }[] } } }
      const groups = data.data?.viewer?.accounts?.[0]?.d1AnalyticsAdaptiveGroups
      if (data.errors?.length || !Array.isArray(groups) || groups.some(g => !g.sum || !Number.isSafeInteger(g.sum.rowsRead) || g.sum.rowsRead < 0 || !Number.isSafeInteger(g.sum.rowsWritten) || g.sum.rowsWritten < 0)) throw Error('invalid analytics')
      const reads = groups.reduce((n,g) => n + g.sum!.rowsRead, 0), writes = groups.reduce((n,g) => n + g.sum!.rowsWritten, 0)
      if (!Number.isSafeInteger(reads) || !Number.isSafeInteger(writes)) throw Error('invalid total')
      target.value = { ...empty, status: 'ok', checked_at: now, reads, writes, level: usageLevel(reads, writes, empty.read_limit, empty.write_limit) }
      target.expires = Math.min(now + 600_000, Date.parse(empty.reset_at))
    } catch {
      // Never turn missing/error/permission-denied analytics into a reassuring 0%.
      target.value = previous ? { ...previous, status: 'unavailable', stale: true } : empty
      target.expires = now + 60_000
    } finally { clearTimeout(timer) }
    return target.value!
  })()
  const pending = target.pending
  void pending.finally(() => { if (target.pending === pending) target.pending = undefined })
  return pending
}
d1UsageApi.get('/storage/usage', async c => { c.header('Cache-Control', 'no-store'); return c.json(await d1Usage(c.env)) })
