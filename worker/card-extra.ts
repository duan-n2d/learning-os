import type { WordExtra } from '../shared/types'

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
  const literal = s(o.literal, 200)
  const use = s(o.use, 200)
  if (pos) out.pos = pos
  if (def_en) out.def_en = def_en
  if (tip) out.tip = tip
  if (literal) out.literal = literal
  if (use) out.use = use
  for (const k of ['examples', 'collocations', 'synonyms', 'antonyms', 'family'] as const) {
    const v = list(o[k], k === 'examples' ? 3 : 8, k === 'examples' ? 300 : 120)
    if (v.length) out[k] = v
  }
  return Object.keys(out).length ? out : null
}
