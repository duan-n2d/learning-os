// Probe the real Worker grade body for the selected unapplied single-choice draft batch.
import { createHash } from 'node:crypto'
import { readFileSync, writeFileSync, existsSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { stripTypeScriptTypes } from 'node:module'
import vm from 'node:vm'

const here = dirname(fileURLToPath(import.meta.url)), root = resolve(here, '..'), repo = resolve(here, '../../../..')
const [batch,phase] = process.argv.slice(2)
if (!/^[0-9]{2}$/.test(batch ?? '') || !/^[a-z0-9-]+$/.test(phase ?? '')) throw new Error('Supply batch and existing phase')
const out = resolve(here, 'runtime-evidence', phase)
if (!existsSync(resolve(out, 'before.json'))) throw new Error('Missing before snapshot')
const target = resolve(out, 'draft-worker-grading.json')
if (existsSync(target)) throw new Error('Keep the previous receipt before rerunning')
const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const source = readFileSync(resolve(repo, 'worker/exam.ts'), 'utf8')
const grade = source.match(/async function grade\([\s\S]*?\n\}/)?.[0]
const normalize = source.match(/function normalize\(s: string\): string \{[\s\S]*?\n\}/)?.[0]
if (!grade || !normalize) throw new Error('Inspect changed Worker function boundaries')
const sandbox = { exports: {}, parseJson: (value, fallback) => { try { return JSON.parse(value) } catch { return fallback } },
  judgeText: () => { throw new Error('External model disabled') }, gradeEssay: () => { throw new Error('External model disabled') } }
vm.createContext(sandbox)
vm.runInContext(stripTypeScriptTypes(normalize + '\n' + grade + '\nexports.grade=grade;', { mode: 'strip' }), sandbox, { timeout: 2000 })
const raw = readFileSync(resolve(root, `question-kernel-replacement-drafts-${batch}.json`))
const drafts = JSON.parse(raw.toString('utf8')), rows = []
for (const draft of drafts.drafts) {
  const q = draft.question
  if (q.type !== 'multi') throw new Error('Supply an oracle for new response types')
  if (JSON.stringify(q.answer)!=='[0,3]') throw new Error('Inspect the changed multi oracle')
  const probes = [...Array.from({length:16},(_,mask)=>[0,1,2,3].filter(i=>mask&(1<<i))), [3,0], [0,0,3], ['0','3'], [false,3], null, '0,3', [-1,0,3]], results = []
  for (const [probeIndex,response] of probes.entries()) {
    const result = await sandbox.exports.grade({}, { ...q, answer: JSON.stringify(q.answer) }, response, 'AI Engineering')
    const expected = probeIndex<16 ? Number(probeIndex===9) : [1,0,1,1,0,0,0][probeIndex-16]
    if (result.correct !== expected || result.score !== expected) throw new Error('Incorrect grading')
    results.push({ response, result })
  }
  rows.push({ bank: draft.bank, number: draft.number, correct_response: q.answer, results })
}
if (rows.length !== drafts.drafts.length) throw new Error('Unexpected proposal count')
const result = { passed: true, proposed_questions: rows.length, checks: rows.length * 23, rows, draft_sha256: sha(raw),
  worker_sha256: sha(readFileSync(resolve(repo, 'worker/exam.ts'))), helper_sha256: sha(readFileSync(fileURLToPath(import.meta.url))),
  scope: 'Actual grade/normalize function bodies; no Worker HTTP/auth/D1 integration or model-quality claim',
  real_database_writes: 0, real_ai_requests: 0, applied: false, seeded: false, deployed: false }
writeFileSync(target, JSON.stringify(result, null, 2) + '\n')
console.log(JSON.stringify({ passed: true, proposed_questions: rows.length, worker_checks: rows.length * 23 }))
