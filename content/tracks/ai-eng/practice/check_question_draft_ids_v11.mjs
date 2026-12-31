// Read-only check of the original, cross-bank and kernel replacement families; frozen helpers remain unchanged.
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync, readdirSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parse } from 'yaml'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const read = name => JSON.parse(readFileSync(join(root, name), 'utf8').replace(/^\uFEFF/, ''))
const qid = (domain, stem) => 's_' + createHash('sha1').update(['ai-eng', domain, stem.trim()].join('\0')).digest('hex').slice(0, 16)
const normalized = stem => stem.normalize('NFKC').toLowerCase().replace(/\s+/g, ' ').trim()
const original = new Map(read('practice/runtime-evidence/question-semantic-review/ledger-01.json').questions.map(q => [q.id, q]))
const banks = new Map(readdirSync(join(root, 'questions')).filter(n => n.endsWith('.yaml')).map(n => [n.slice(0, -5), parse(readFileSync(join(root, 'questions', n), 'utf8'))]))
const live = new Set(), stems = new Set(), proposed = new Set(), replaced = new Set()
for (const [bank, doc] of banks) {
  doc.questions.forEach((q, index) => {
    const id = qid(doc.domain, q.stem), row = original.get(id)
    assert(row && !live.has(id))
    assert.equal(row.bank, bank)
    assert.equal(row.number, index + 1)
    assert.deepEqual(q, row.question)
    live.add(id)
    stems.add(normalized(q.stem))
  })
}
assert.equal(live.size, 350)
for (let i = 1; i <= 4; i++) {
  for (const draft of read(`question-replacement-drafts-${String(i).padStart(2, '0')}.json`).drafts) {
    const doc = banks.get(draft.bank), oldId = qid(doc.domain, doc.questions[draft.number - 1].stem)
    const id = qid(doc.domain, draft.question.stem)
    assert.equal(oldId, draft.old_id)
    assert(!live.has(id) && !proposed.has(id) && !replaced.has(oldId))
    proposed.add(id)
    replaced.add(oldId)
    stems.add(normalized(draft.question.stem))
  }
}
assert.equal(proposed.size, 29)
const ledger = read('practice/runtime-evidence/question-semantic-review/cross-bank-ledger-01.json')
const allowed = new Set([...ledger.additional_duplicate_question_targets, ...ledger.additional_assessment_scope_targets].map(x => x.id))
const kernelAllowed = new Set(read('practice/runtime-evidence/question-projected-scope-review-01/review.json').cumulative_new_targets.map(x => x.old_id))
const files = readdirSync(root).filter(name => /^question-(?:cross-bank|kernel-replacement)-drafts-\d\d\.json$/.test(name)).sort()
const batches = []
for (const name of files) {
  const number = name.match(/(\d\d)\.json$/)[1], draftFile = read(name)
  assert.equal(draftFile.applied, false)
  const proof = read(`practice/runtime-evidence/${name.replace(/\.json$/, '')}/native.json`)
  assert.equal(proof.draft_sha256, createHash('sha256').update(readFileSync(join(root, name))).digest('hex'))
  const familyAllowed = name.startsWith('question-kernel-') ? kernelAllowed : allowed
  assert.equal(proof.passed, true)
  for (const draft of draftFile.drafts) {
    const doc = banks.get(draft.bank), q = draft.question
    const oldId = qid(doc.domain, doc.questions[draft.number - 1].stem), newId = qid(doc.domain, q.stem)
    const mapping = proof.mappings.find(x => x.bank === draft.bank && x.number === draft.number)
    assert(mapping && mapping.old_id === oldId && mapping.proposed_new_id === newId)
    assert(familyAllowed.has(oldId) && !replaced.has(oldId))
    assert(!live.has(newId) && !proposed.has(newId))
    assert(!stems.has(normalized(q.stem)))
    assert(['single','multi'].includes(q.type))
    assert.equal(q.options.length, 4)
    assert.equal(new Set(q.options).size, 4)
    if(q.type==='single') assert(Number.isInteger(q.answer) && q.answer >= 0 && q.answer < 4)
    else assert(Array.isArray(q.answer) && q.answer.length>0 && new Set(q.answer).size===q.answer.length && q.answer.every(v=>Number.isInteger(v)&&v>=0&&v<4))
    assert([1, 2, 3].includes(q.difficulty))
    proposed.add(newId)
    replaced.add(oldId)
    stems.add(normalized(q.stem))
  }
  batches.push({ family: name.startsWith('question-kernel-') ? 'kernel-replacement' : 'cross-bank', batch: number, proposals: draftFile.drafts.length })
}
console.log(JSON.stringify({ passed: true, live_questions_compared: 350, original_proposals: 29, additional_batches: batches,
  total_proposed_IDs_verified: proposed.size, proposed_ID_collisions: 0, additional_normalized_stem_duplicates: 0,
  live_ID_changes: 0, applied: false }))

const previous = read('practice/runtime-evidence/question-kernel-replacement-drafts-01/native.json').previous_draft_sha256
for (const [name, digest] of Object.entries(previous)) assert.equal(createHash('sha256').update(readFileSync(join(root, name))).digest('hex'), digest)
assert.equal(proposed.size, 109)
