const WEEKDAYS = ['Chủ nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy']
export const WEEKDAY_SHORT = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']

const pad = (n: number) => String(n).padStart(2, '0')

/** "2026-11-28" → Date at local noon (avoids TZ edge cases). */
export function parseDay(s: string) {
  const [y, m, d] = s.split('-').map(Number)
  return new Date(y, m - 1, d, 12)
}

export const weekdayName = (d: Date) => WEEKDAYS[d.getDay()]
export const dayMonth = (d: Date) => `${pad(d.getDate())}/${pad(d.getMonth() + 1)}`
export const dayMonthYear = (d: Date) => `${pad(d.getDate())}/${pad(d.getMonth() + 1)}/${d.getFullYear()}`
export const clock = (ms: number) => {
  const d = new Date(ms)
  return `${pad(d.getHours())}:${pad(d.getMinutes())}`
}

export function minutesText(min: number) {
  const m = Math.round(min)
  if (m < 60) return `${m} phút`
  const h = Math.floor(m / 60)
  const r = m % 60
  return r ? `${h} giờ ${r} phút` : `${h} giờ`
}

/** Spoken-style duration until `ms` from `now`: "1 phút", "3 ngày". */
export function untilText(ms: number, now = Date.now()) {
  const s = Math.max(0, (ms - now) / 1000)
  if (s < 90) return '1 phút'
  const min = s / 60
  if (min < 60) return `${Math.round(min)} phút`
  const h = min / 60
  if (h < 24) return `${Math.round(h)} giờ`
  const d = h / 24
  if (d < 31) return `${Math.round(d)} ngày`
  const mo = d / 30.4
  if (mo < 12) return `${Math.round(mo)} tháng`
  return `${(d / 365).toFixed(1).replace('.', ',')} năm`
}

export function agoText(ms: number, now = Date.now()) {
  const s = (now - ms) / 1000
  if (s < 60) return 'vừa xong'
  if (s < 3600) return `${Math.round(s / 60)} phút trước`
  if (s < 86400) return `${Math.round(s / 3600)} giờ trước`
  const d = Math.round(s / 86400)
  if (d === 1) return 'hôm qua'
  if (d < 31) return `${d} ngày trước`
  return dayMonthYear(new Date(ms))
}

export const pct = (a: number, b: number) => (b ? Math.round((a / b) * 100) : 0)

const CJK = /[㐀-鿿豈-﫿]/
export const hasHan = (s: string) => CJK.test(s)
export const isAllHan = (s: string) => /^[㐀-鿿豈-﫿]+$/.test(s.trim())

/** BCP-47 tag for content of a track language. */
export function contentLang(trackLang: string | null | undefined): string | undefined {
  if (!trackLang) return undefined
  if (trackLang.startsWith('zh')) return 'zh-Hans'
  return trackLang.split('-')[0]
}

export function firstLine(s: string, max = 90) {
  const line = s.replace(/[#>*_`]/g, '').split('\n').find((l) => l.trim()) ?? ''
  return line.length > max ? line.slice(0, max - 1).trimEnd() + '…' : line
}
