// Probe the actual worker normalizer without API calls or database writes.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, resolve } from 'node:path'
const here = dirname(fileURLToPath(import.meta.url))
const repo = resolve(here, '../../../..')
const worker = readFileSync(resolve(repo, 'worker/exam.ts'), 'utf8')
const body = worker.match(/function normalize\(s: string\): string \{([\s\S]*?)\n\}/)?.[1]
if (!body) throw new Error('Worker normalize function changed;inspect before probing')
const normalize = new Function('s', body)
const cases = [
  ['ÉCOLE', 'école', true, 'case'],
  ['e\u0301cole', 'école', true, 'canonical Unicode composition'],
  [' école. ', 'école', true, 'outer whitespace/punctuation'],
  ['ecole', 'école', false, 'accent preserved'],
  ['a', 'à', false, 'accent changes a word'],
  ["l'école", 'l’école', false, 'inner apostrophe is not automatically unified'],
  ['soixante dix', 'soixante-dix', false, 'inner hyphen is not removed'],
]
const rows = cases.map(([input, reference, expected, reason]) => {
  const actual = normalize(input) === normalize(reference)
  if (actual !== expected) throw new Error(`Unexpected result:${reason}`)
  return { input, reference, actual, expected, reason }
})
const ai = readFileSync(resolve(repo, 'worker/ai.ts'), 'utf8')
const result = {
  node: process.version,
  source: 'worker/exam.ts actual normalize body;worker/ai.ts judgeText instruction inspected',
  rows,
  ai_prompt_rejects_missing_accents: ai.includes('Minor accent or tone-mark omissions are NOT acceptable in language courses.'),
  scope: 'Exact-match fast path only;AI fallback not invoked or evaluated;no guarantee about every model response',
  api_calls: 0, database_writes: 0, passed: true,
}
const out = resolve(here, 'runtime-evidence/a1/answer-normalization.json')
mkdirSync(dirname(out), { recursive: true })
writeFileSync(out, JSON.stringify(result, null, 2) + '\n')
console.log(JSON.stringify(result, null, 2))
