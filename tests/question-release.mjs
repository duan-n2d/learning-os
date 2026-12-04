import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { readFileSync, writeFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { stripTypeScriptTypes } from 'node:module'
import vm from 'node:vm'
import { parse } from 'yaml'

const reportPath = 'docs/releases/2026-12-04-question-revisions.json'
const report = JSON.parse(readFileSync(reportPath, 'utf8'))
const files = execFileSync('git', ['ls-tree', '-r', '--name-only', report.base, 'content'], { encoding: 'utf8' }).trim().split('\n')
const objects = execFileSync('git', ['cat-file', '--batch'], { input: files.map(p => `${report.base}:${p}\n`).join(''), maxBuffer: 32e6 })
const originals = new Map(); let offset = 0
for (const p of files) {
  const end = objects.indexOf(10, offset), size = Number(objects.subarray(offset, end).toString().split(' ')[2])
  assert(Number.isInteger(size)); originals.set(p, objects.subarray(end + 1, end + 1 + size).toString('utf8'))
  offset = end + size + 2
}
const norm = s => s.replaceAll('\r\n', '\n')
const sha = s => createHash('sha256').update(s).digest('hex')
const id = (...parts) => 's_' + createHash('sha1').update(parts.join('\0')).digest('hex').slice(0, 16)
const seed = files.filter(p => /\/tracks\/[^/]+\/(?:decks|questions|learn|library)\//.test(p) || /\/(?:track|path|month)\.yaml$/.test(p) || p.startsWith('content/concepts/'))
const changed = seed.filter(p => norm(originals.get(p)) !== norm(readFileSync(p, 'utf8')))
assert.deepEqual(changed.sort(), ['content/tracks/ai-eng/questions/llm-basics.yaml', 'content/tracks/ai-eng/questions/rag.yaml'])
function identities(read) {
  const out = { cards: [], questions: [], learn: [], path: [], library: [] }
  for (const p of seed) {
    const track = p.split('/')[2]
    if (p.includes('/library/')) { out.library.push(`${track}--${p.split('/').at(-1).replace(/\.md$/, '')}`); continue }
    if (!p.endsWith('.yaml')) continue
    const doc = parse(read(p))
    if (p.includes('/decks/')) for (const c of doc.cards ?? []) out.cards.push(id(doc.id, c.front.trim()))
    if (p.includes('/questions/')) for (const q of doc.questions ?? []) out.questions.push(id(track, doc.domain, q.stem.trim()))
    if (p.includes('/learn/')) out.learn.push(`${track}--${doc.id}`)
    if (p.endsWith('/path.yaml')) for (const c of doc.chapters ?? []) for (const l of c.lessons ?? []) out.path.push(`${track}--${l.id}`)
  }
  for (const values of Object.values(out)) values.sort()
  return out
}
const current = identities(p => readFileSync(p, 'utf8'))
assert.deepEqual(current, identities(p => originals.get(p)))
const worker = readFileSync('worker/exam.ts', 'utf8')
const grade = worker.match(/async function grade\([\s\S]*?\n\}/)[0]
const normalize = worker.match(/function normalize\(s: string\): string \{[\s\S]*?\n\}/)[0]
const sandbox = { exports: {}, parseJson: (v, f) => { try { return JSON.parse(v) } catch { return f } }, judgeText: () => { throw Error('External AI disabled') }, gradeEssay: async () => ({ score: 8, feedback: 'Test stub, not AI quality' }) }
vm.createContext(sandbox)
vm.runInContext(stripTypeScriptTypes(normalize + '\n' + grade + '\nexports.grade=grade;', { mode: 'strip' }), sandbox)
let checks = 0
for (const file of changed) {
  const old = parse(originals.get(file)), next = parse(readFileSync(file, 'utf8'))
  assert.equal(old.questions.length, next.questions.length)
  for (const [i, q] of next.questions.entries()) {
    const prior = old.questions[i]
    for (const field of ['stem', 'type', 'difficulty']) assert.deepEqual(q[field], prior[field])
    const qid = id('ai-eng', next.domain, q.stem.trim())
    if (!report.changed.some(r => r.id === qid)) { assert.deepEqual(q, prior); continue }
    const responses = q.type === 'single' ? [0, 1, 2, 3, null, -1, String(q.answer)] : q.type === 'multi' ? Array.from({length: 2 ** q.options.length}, (_, mask) => q.options.map((_, j) => j).filter(j => mask & (1 << j))) : q.type === 'essay' ? ['Local grading delegation fixture. '.repeat(30), ''] : [...q.answer, '']
    for (const response of responses) {
      const result = await sandbox.exports.grade({}, { ...q, answer: JSON.stringify(q.answer) }, response, 'AI Engineering')
      const expected = q.type === 'single' ? typeof response === 'number' && response === q.answer : q.type === 'multi' ? JSON.stringify(response) === JSON.stringify([...q.answer].sort((a,b) => a-b)) : response !== ''
      assert.equal(result.correct, Number(expected)); checks++
    }
  }
}
report.audit = { passed: true, seed_sources: seed.length, inventory: Object.fromEntries(Object.entries(current).map(([k,v]) => [k,v.length])), identity_changes: 0, grading_checks: checks, external_ai_calls: 0, source_sha256: Object.fromEntries(changed.map(p => [p, sha(readFileSync(p))])), scope: 'Actual worker grade/normalize bodies; essay judge is a stub. No live provider or learner proficiency assessment.' }
writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n')
console.log(JSON.stringify(report.audit))
