// Prepare only reviewed revisions of questions already present in production.
// Run from an isolated worktree; never import the unfinished AI curriculum.
import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { parse, stringify } from 'yaml'

const base = 'da24ea80a694813cee2141407930e19e361901d9'
const source = process.argv[2]
assert(source, 'Pass the reviewed workspace root')
const id = (domain, stem) => 's_' + createHash('sha1').update(['ai-eng', domain, stem.trim()].join('\0')).digest('hex').slice(0, 16)
const report = { base, banks: [], changed: [], skipped: [], identity_changes: 0 }
for (const bank of ['llm-basics', 'rag']) {
  const file = `content/tracks/ai-eng/questions/${bank}.yaml`
  const original = parse(execFileSync('git', ['show', `${base}:${file}`], { encoding: 'utf8' }))
  const reviewed = parse(readFileSync(`${source}/${file}`, 'utf8'))
  const match = new Map(reviewed.questions.map(q => [id(reviewed.domain, q.stem), q]))
  for (const q of original.questions) {
    const key = id(original.domain, q.stem), next = match.get(key)
    if (!next || (bank === 'llm-basics' && reviewed.questions.indexOf(next) === 7)) {
      report.skipped.push({ id: key, bank, reason: !next ? 'No exact reviewed stem; preserve original identity' : 'Stem factual correction still awaits approval' })
      continue
    }
    assert.equal(q.type, next.type)
    const changes = []
    for (const field of ['options', 'answer', 'explanation']) {
      if (JSON.stringify(q[field]) !== JSON.stringify(next[field])) {
        q[field] = structuredClone(next[field]); changes.push(field)
      }
    }
    if (changes.length) report.changed.push({ id: key, bank, stem: q.stem, fields: changes, reviewed_number: reviewed.questions.indexOf(next) + 1 })
  }
  writeFileSync(file, stringify(original, { lineWidth: 110 }))
  report.banks.push({ bank, count: original.questions.length })
}
assert(report.changed.length > 0)
writeFileSync('docs/releases/2026-12-04-question-revisions.json', JSON.stringify(report, null, 2) + '\n')
console.log(JSON.stringify({ changed: report.changed.length, skipped: report.skipped.length, banks: report.banks }))
