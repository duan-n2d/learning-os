// Writing rules a learner can feel, checked before merge: node scripts/content-quality.mjs [--check]
// 1. "Bắt đầu từ số 0" lessons and decks: every point has at least two examples, each with its meaning.
// 2. Every track: no glued words, no explanation that names an option by number (the seed shuffles options), no editor notes.
// Rule 2 has a per-track ceiling in content/quality-baseline.json. It may only go down: lower it when a track is cleaned.
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parse } from 'yaml'

const ROOT = join(fileURLToPath(new URL('.', import.meta.url)), '..')
const TRACKS = join(ROOT, 'content', 'tracks')
const BASELINE = join(ROOT, 'content', 'quality-baseline.json')
const START = 'Bắt đầu từ số 0'
const TRANSLATED = /[(（][^()（）]*[)）]\s*$/

/** Prose only: code, links, formulas and phonetics have their own spacing. */
const prose = (s) => String(s ?? '').replace(/```[\s\S]*?```/g, ' ').replace(/`[^`]*`/g, ' ').replace(/\]\([^)]*\)/g, '] ').replace(/https?:\/\/\S+/g, ' ').replace(/\S*@\S+/g, ' ').replace(/(^|\s)\/[^/\n]{1,60}\/(?=[\s.,;:!?)]|$)/g, ' ')
const VI = 'a-zàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ'
const GLUED = new RegExp(`[${VI}]{2,}[,;][${VI}]{2,}`, 'gu')
const BY_NUMBER = /(?:phương án|lựa chọn|đáp án|option)\s+(?:số\s+)?\d\b/giu
const EDITOR = /distractor|form ?id|assessment-map|review-progress|trong curriculum|không tự là bằng chứng|sublist ?\d/giu

export function countIssues(field, text) {
  const t = prose(text)
  const out = []
  for (const m of t.matchAll(GLUED)) out.push(['glued', m[0]])
  for (const m of t.matchAll(EDITOR)) out.push(['editor-note', m[0]])
  if (field === 'explanation') for (const m of t.matchAll(BY_NUMBER)) out.push(['option-by-number', m[0]])
  return out
}

export function startLessonErrors(L) {
  const out = []
  for (const [i, s] of (L.steps ?? []).entries()) {
    const n = (s.examples?.length ?? 0) + (s.sounds?.length ?? 0)
    if (n < 2) out.push(`step ${i + 1} "${s.title}" has ${n} example(s), needs at least 2`)
  }
  if ((L.check ?? []).length < 3) out.push('needs at least 3 check questions')
  return out
}

export function startCardErrors(c) {
  const examples = [c.example, ...(c.extra?.examples ?? [])].filter(Boolean)
  const out = []
  if (examples.length < 2) out.push(`card "${c.front}" has ${examples.length} example(s), needs at least 2`)
  for (const e of examples) if (!TRANSLATED.test(e)) out.push(`card "${c.front}": example without its meaning in brackets: ${e}`)
  return out
}

const files = (dir, ext) => (existsSync(dir) ? readdirSync(dir).filter((f) => ext.test(f)).sort().map((f) => join(dir, f)) : [])
/** Every string a learner reads, with the key it sits under. */
function* strings(value, key = '') {
  if (typeof value === 'string') yield [key, value]
  else if (Array.isArray(value)) for (const v of value) yield* strings(v, key)
  else if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) if (!['id', 'url', 'tags', 'concepts', 'reading', 'deck', 'diagram', 'answer'].includes(k)) yield* strings(v, k)
}

function run() {
  const errors = [], counts = {}, samples = []
  for (const track of readdirSync(TRACKS, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name)) {
    const base = join(TRACKS, track)
    counts[track] = 0
    const scan = (file, key, text) => { for (const [kind, hit] of countIssues(key, text)) { counts[track]++; samples.push(`${relative(ROOT, file)}: ${kind}: ${hit}`) } }
    for (const file of [...files(base, /^(path|month)\.yaml$/), ...['decks', 'learn', 'questions'].flatMap((d) => files(join(base, d), /\.ya?ml$/))]) {
      const doc = parse(readFileSync(file, 'utf8'))
      for (const [key, text] of strings(doc)) scan(file, key, text)
      const where = relative(ROOT, file)
      if (doc?.chapter === START) errors.push(...startLessonErrors(doc).map((e) => `${where}: ${e}`))
      if (/^[a-z]{2}-start(-|$)/.test(doc?.id ?? '') && doc.cards) errors.push(...doc.cards.flatMap(startCardErrors).map((e) => `${where}: ${e}`))
    }
    for (const file of files(join(base, 'library'), /\.md$/)) scan(file, 'body', readFileSync(file, 'utf8'))
  }
  if (process.argv.includes('--update')) { writeFileSync(BASELINE, JSON.stringify(counts, null, 2) + '\n'); console.log('Baseline written.') }
  const limits = existsSync(BASELINE) ? JSON.parse(readFileSync(BASELINE, 'utf8')) : {}
  for (const [track, n] of Object.entries(counts)) {
    console.log(`${track}: ${n} (ceiling ${limits[track] ?? 0})`)
    if (n > (limits[track] ?? 0)) errors.push(`${track}: ${n} writing issue(s), ceiling is ${limits[track] ?? 0}. Run with --list ${track} to see them.`)
  }
  const at = process.argv.indexOf('--list')
  if (at > 0) console.log(samples.filter((s) => s.includes(join('tracks', process.argv[at + 1] ?? ''))).join('\n'))
  if (errors.length) { console.error(`\n${errors.length} error(s):\n- ${errors.join('\n- ')}`); if (process.argv.includes('--check')) process.exitCode = 1 }
}
if (process.argv[1] === fileURLToPath(import.meta.url)) run()
