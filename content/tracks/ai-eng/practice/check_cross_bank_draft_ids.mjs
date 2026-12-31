// Independent Node/YAML identity check; does not seed or rewrite any source.
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync, readdirSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parse } from 'yaml'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const read = p => JSON.parse(readFileSync(p, 'utf8').replace(/^\uFEFF/, ''))
const qid = (domain, stem) => 's_' + createHash('sha1').update(['ai-eng', domain, stem.trim()].join('\0')).digest('hex').slice(0, 16)
const originals = new Map(read(join(root, 'practice/runtime-evidence/question-semantic-review/ledger-01.json')).questions.map(q => [q.id, q]))
const banks = new Map(readdirSync(join(root, 'questions')).filter(n => n.endsWith('.yaml')).map(n => [n.slice(0, -5), parse(readFileSync(join(root, 'questions', n), 'utf8'))]))
const live = new Set()
const stems = new Set()
const normalizeStem = stem => stem.normalize('NFKC').toLowerCase().replace(/\s+/g, ' ').trim()
for (const [bank, doc] of banks) {
  doc.questions.forEach((q, index) => {
    const id = qid(doc.domain, q.stem), before = originals.get(id)
    assert(before && !live.has(id))
    assert.equal(before.bank, bank)
    assert.equal(before.number, index + 1)
    assert.deepEqual(q, before.question)
    live.add(id)
    stems.add(normalizeStem(q.stem))
  })
}
assert.equal(live.size, 350)
const priorProposals = new Set(), priorTargets = new Set()
for (let i = 1; i <= 4; i++) {
  for (const d of read(join(root, `question-replacement-drafts-${String(i).padStart(2, '0')}.json`)).drafts) {
    const id = qid(banks.get(d.bank).domain, d.question.stem)
    assert(!live.has(id) && !priorProposals.has(id))
    priorProposals.add(id)
    stems.add(normalizeStem(d.question.stem))
    priorTargets.add(d.old_id)
  }
}
assert.equal(priorProposals.size, 29)
const proof = read(join(root, 'practice/runtime-evidence/question-cross-bank-drafts-01/native.json'))
const ledger = read(join(root, 'practice/runtime-evidence/question-semantic-review/cross-bank-ledger-01.json'))
const allowed = new Set([...ledger.additional_duplicate_question_targets, ...ledger.additional_assessment_scope_targets].map(x => x.id))
const proposed = new Set(), targets = new Set()
for (const draft of read(join(root, 'question-cross-bank-drafts-01.json')).drafts) {
  const doc = banks.get(draft.bank), old = doc.questions[draft.number - 1]
  const oldId = qid(doc.domain, old.stem), newId = qid(doc.domain, draft.question.stem)
  const row = proof.mappings.find(x => x.bank === draft.bank && x.number === draft.number)
  assert(row && row.old_id === oldId && row.proposed_new_id === newId)
  assert(allowed.has(oldId) && !priorTargets.has(oldId) && !targets.has(oldId))
  assert(!live.has(newId) && !priorProposals.has(newId) && !proposed.has(newId))
  assert(!stems.has(normalizeStem(draft.question.stem)))
  stems.add(normalizeStem(draft.question.stem))
  targets.add(oldId)
  proposed.add(newId)
}
assert.equal(proposed.size, 6)
console.log(JSON.stringify({ passed: true, live_questions_compared: 350, prior_proposed_IDs_compared: 29,
  additional_proposed_IDs_verified: 6, proposed_ID_collisions: 0, additional_normalized_stem_duplicates: 0,
  live_ID_changes: 0, applied: false }))
