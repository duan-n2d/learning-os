// Probe the worker's exact-match normalization with Chinese/pinyin fixtures.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, resolve } from 'node:path'
import { parse } from 'yaml'
const here = dirname(fileURLToPath(import.meta.url))
const repo = resolve(here, '../../../..')
const worker = readFileSync(resolve(repo, 'worker/exam.ts'), 'utf8')
const body = worker.match(/function normalize\(s: string\): string \{([\s\S]*?)\n\}/)?.[1]
if (!body) throw new Error('Worker normalizer changed;inspect it before probing')
const normalize = new Function('s', body)
const bank = parse(readFileSync(resolve(here, '../questions/characters-pinyin-2.yaml'), 'utf8'))
const water = bank.questions.find(q => q.stem.startsWith('Viết pinyin của 水'))
if (!water || water.type !== 'text' || !Array.isArray(water.answer)) throw new Error('Inspect the water question before probing')
const female = bank.questions.find(q => q.stem.startsWith('Viết pinyin của 女'))
if (!female || female.type !== 'text' || !Array.isArray(female.answer)) throw new Error('Inspect the 女 question before probing')
const cases = [
  ['SHUǏ', 'shuǐ', true, 'case'],
  ['shui\u030c', 'shuǐ', true, 'decomposed caron and composed caron'],
  [' shuǐ。 ', 'shuǐ', true, 'outer whitespace and Chinese full stop'],
  ['shuĭ', 'shuǐ', false, 'breve is not the third-tone caron'],
  ['shui', 'shuǐ', false, 'tone omitted'],
  ['shui3', 'shuǐ', false, 'numeric tones require an explicit answer variant'],
  ['nǚ', 'nù', false, 'umlaut and tone matter'],
  ['nv', 'nǚ', false, 'IME shorthand is not converted by normalize'],
]
const rows = cases.map(([input, reference, expected, reason]) => {
  const actual = normalize(input) === normalize(reference)
  if (actual !== expected) throw new Error(`Unexpected result:${reason}`)
  return { input, reference, expected, actual, reason }
})
const result = {
  node: process.version, source: 'worker/exam.ts actual normalize body', rows,
  accepted_water_variants: water.answer,
  accepted_water_inputs_checked: ['shuǐ', 'shui\u030c', 'SHUǏ', 'shui3'].every(s => water.answer.some(a => normalize(s) === normalize(a))),
  rejected_water_inputs_checked: ['shuĭ', 'shui', 'shuì'].every(s => !water.answer.some(a => normalize(s) === normalize(a))),
  accepted_female_variants: female.answer,
  accepted_female_inputs_checked: ['nǚ', 'nü3', 'nu\u0308\u030c'].every(s => female.answer.some(a => normalize(s) === normalize(a))),
  rejected_female_inputs_checked: ['nü', 'nv', 'nu3', 'nù'].every(s => !female.answer.some(a => normalize(s) === normalize(a))),
  api_calls: 0, database_writes: 0,
  limits: ['Exact-match path only;AI fallback was not invoked or evaluated.', 'This is not a learner pronunciation or listening assessment.'], passed: true,
}
if (!result.accepted_water_inputs_checked || !result.rejected_water_inputs_checked || !result.accepted_female_inputs_checked || !result.rejected_female_inputs_checked) throw new Error('Answer fixtures failed')
mkdirSync(resolve(here, 'runtime-evidence'), { recursive: true })
writeFileSync(resolve(here, 'runtime-evidence/pinyin-normalization.json'), JSON.stringify(result, null, 2) + '\n')
console.log(JSON.stringify(result, null, 2))
