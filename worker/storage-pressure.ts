import type { Env } from './util'

/** Best-effort isolate-local circuit, never stored in the unavailable database. */
const pauses = new WeakMap<object, number>()
export function isD1QuotaError(error: unknown): boolean {
  let current = error
  for (let depth = 0; depth < 4 && current; depth++) {
    const message = current instanceof Error ? current.message : String(current)
    if (/exceeded D1.*daily.*(?:row|read|write).*limit|D1.*(?:daily|free tier).*limit.*exceeded|D1.*quota.*exceeded|D1.*exceeded.*quota/i.test(message)) return true
    current = current instanceof Error ? current.cause : null
  }
  return false
}
export function noteD1Quota(env: Env, now = Date.now()) { pauses.set(env.DB, now + 60_000) }
export function storageState(env: Env, now = Date.now()) {
  const until = pauses.get(env.DB) ?? 0
  return {
    writes_paused: env.D1_WRITE_MODE === 'read-only',
    background_paused: env.D1_BACKGROUND_PAUSED === 'true' || env.D1_WRITE_MODE === 'read-only',
    quota_cooldown: until > now,
    retry_after: until > now ? Math.ceil((until - now) / 1000) : 0,
    daily_reset_at: new Date((Math.floor(now / 86_400_000) + 1) * 86_400_000).toISOString(),
  }
}
export function backgroundPaused(env: Env) {
  const state = storageState(env)
  return state.background_paused || state.quota_cooldown
}
/** Queue maximum delay is bounded; do not retry quota outages every 30 seconds. */
export function quotaRetrySeconds(now = Date.now()) {
  return Math.max(60, Math.min(3600, Math.ceil(((Math.floor(now / 86_400_000) + 1) * 86_400_000 - now) / 1000)))
}
export const storageUnavailableMessage = 'D1 đang tạm giới hạn truy vấn. Nội dung chưa được xác nhận lưu; giữ bản nháp và thử lại sau. Trang đang mở vẫn có thể xem; dữ liệu mới có thể chưa tải được.'
