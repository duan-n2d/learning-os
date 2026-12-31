// Independent Node/YAML check of old/current and proposed question identities.
import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'
import { parse } from 'yaml'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const evidence = join(root, 'practice/runtime-evidence/question-semantic-review')
const read = path => JSON.parse(readFileSync(path, 'utf8'))
const id = (domain, stem) => 's_' + createHash('sha1').update(['ai-eng', domain, stem.trim()].join('\0')).digest('hex').slice(0, 16)
const original = new Map(read(join(evidence, 'ledger-01.json')).questions.map(row => [row.id, row]))
const banks = new Map(readdirSync(join(root, 'questions')).filter(name => name.endsWith('.yaml'))
  .map(name => [name.slice(0, -5), parse(readFileSync(join(root, 'questions', name), 'utf8'))]))
const current = new Set()
for (const [bank, doc] of banks) {
  for (const [index, question] of doc.questions.entries()) {
    const key = id(doc.domain ?? bank, question.stem)
    const before = original.get(key)
    assert(before && !current.has(key))
    assert.equal(before.bank, bank)
    assert.equal(before.number, index + 1)
    assert.deepEqual(question, before.question)
    current.add(key)
  }
}
assert.equal(current.size, 350)
assert.deepEqual(current, new Set(original.keys()))
const proposed = new Set(), replaced = new Set()
for (const [batch, receipt] of [
  ['01', 'replacement-drafts-01-v2.json'], ['02', 'replacement-drafts-02.json'],
  ['03', 'replacement-drafts-03-final.json'], ['04', 'replacement-drafts-04.json']
]) {
  const drafts = read(join(root, `question-replacement-drafts-${batch}.json`))
  const proof = read(join(evidence, receipt))
  for (const draft of drafts.drafts) {
    const doc = banks.get(draft.bank), domain = doc.domain ?? draft.bank
    assert.equal(id(domain, doc.questions[draft.number - 1].stem), draft.old_id)
    assert(!replaced.has(draft.old_id))
    replaced.add(draft.old_id)
    const next = id(domain, draft.question.stem)
    assert.equal(next, proof.mappings.find(row => row.old_id === draft.old_id).proposed_new_id)
    assert(!current.has(next) && !proposed.has(next))
    proposed.add(next)
  }
}
assert.equal(proposed.size, 29)
assert.equal(replaced.size, 29)
console.log(JSON.stringify({ passed: true, current_questions_compared: current.size,
  proposed_ids_verified: proposed.size, current_ids_changed: 0, applied: false }))
