// Project approved-for-review drafts in memory. Never seed or edit source questions.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { resolve, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { stripTypeScriptTypes } from 'node:module'
import vm from 'node:vm'
import YAML from 'yaml'

const track = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const repo = resolve(track, '../../..')
const out = process.argv[2]
if (!out) throw Error('Supply a temporary output directory')
mkdirSync(out, { recursive: true })
const json = file => JSON.parse(readFileSync(resolve(track, file), 'utf8'))
const sha = text => createHash('sha256').update(text).digest('hex')
const id = (domain, stem) => 's_' + createHash('sha1').update(`ai-eng\0${domain}\0${stem.trim()}`).digest('hex').slice(0, 16)
const previous = json('question-draft-assessment-map-20.json').rows.filter(r => r.draft_file !== 'question-kernel-replacement-drafts-10.json')
if (previous.length !== 85) throw Error('Expected 85 prior mapped proposals')
const additions = json('question-kernel-replacement-drafts-10.json').drafts
const plan = json('kernel-completion-plan.json').lessons
const rows = [...previous, ...additions.map(d => ({ bank: d.bank, number: d.number, old_id: d.old_id,
  proposed_new_id: d.proposed_new_id, domain: d.bank === 'agents' ? 'agents-mcp' : d.bank,
  difficulty: d.question.difficulty, stage: d.bank === 'graph' ? 'optional' : d.bank === 'agents' ? 'B5' : 'B6',
  required_lessons: d.required_lessons, required_readings: d.prerequisite_targets,
  earliest_checkpoint: d.proposed_earliest_checkpoint, optional: d.bank === 'graph',
  draft_file: 'question-kernel-replacement-drafts-10.json', question_applied: false,
  runtime_checkpoint_filter_enforced: false }))]
if (rows.length !== 109) throw Error('Expected 109 proposals')
const banks = new Map(), oldIDs = new Set(), proposedIDs = new Set(), detail = []
for (const row of rows) {
  if (!banks.has(row.bank)) banks.set(row.bank, YAML.parse(readFileSync(resolve(track, 'questions', row.bank + '.yaml'), 'utf8')))
  const bank = banks.get(row.bank), old = bank.questions[row.number - 1]
  const draft = json(row.draft_file).drafts.find(d => d.bank === row.bank && d.number === row.number)
  if (!old || !draft || id(bank.domain, old.stem) !== row.old_id || id(bank.domain, draft.question.stem) !== row.proposed_new_id)
    throw Error('ID/source mismatch: ' + JSON.stringify(row))
  if (oldIDs.has(row.old_id) || proposedIDs.has(row.proposed_new_id)) throw Error('Duplicate proposal identities')
  oldIDs.add(row.old_id); proposedIDs.add(row.proposed_new_id)
  if (!row.required_lessons.length || !row.required_readings.length) throw Error('Missing prerequisite')
  for (const reading of row.required_readings) readFileSync(resolve(track, reading))
  detail.push({ ...row, old_question: old, proposed_question: draft.question })
  bank.questions[row.number - 1] = draft.question
}
const exact = new Map(), difficulty = {}, allIDs = new Set()
// Read untouched banks too: assertions cover the entire projected bank, not just replacements.
for (const bankName of ['foundations', 'llm-basics', 'rag', 'text-to-sql', 'safety', 'agents', 'llmops', 'graph']) {
  const bank = banks.get(bankName) ?? YAML.parse(readFileSync(resolve(track, 'questions', bankName + '.yaml'), 'utf8'))
  for (const q of bank.questions) {
    const key = q.stem.normalize('NFKC').toLocaleLowerCase('vi').replace(/\s+/g, ' ').trim()
    if (exact.has(key)) throw Error('Duplicate projected stem: ' + key)
    exact.set(key, bankName)
    const qid = id(bank.domain, q.stem)
    if (allIDs.has(qid)) throw Error('Duplicate projected ID')
    allIDs.add(qid)
    difficulty[bank.domain] ??= [0, 0, 0]
    difficulty[bank.domain][q.difficulty - 1]++
  }
}
const source = readFileSync(resolve(repo, 'worker/exam.ts'), 'utf8')
const grade = source.match(/async function grade\([\s\S]*?\n\}/)?.[0]
const normalize = source.match(/function normalize\(s: string\): string \{[\s\S]*?\n\}/)?.[0]
if (!grade || !normalize) throw Error('Inspect changed grading function boundaries')
const sandbox = { exports: {}, parseJson: (v, f) => { try { return JSON.parse(v) } catch { return f } },
  judgeText: () => { throw Error('External model disabled') }, gradeEssay: () => { throw Error('External model disabled') } }
vm.createContext(sandbox)
vm.runInContext(stripTypeScriptTypes(normalize + '\n' + grade + '\nexports.grade=grade;', { mode: 'strip' }), sandbox)
let checks = 0
for (const row of detail) {
  const q = row.proposed_question
  if (!['single', 'multi'].includes(q.type) || q.options.length !== 4)
    throw Error('Supply a specific oracle for new answer types')
  const responses = q.type === 'single' ? [0, 1, 2, 3, null, -1, 4, String(q.answer), true, []]
    : Array.from({ length: 16 }, (_, mask) => [0, 1, 2, 3].filter(i => mask & (1 << i)))
  if (q.type === 'single' && (!Number.isInteger(q.answer) || q.answer < 0 || q.answer > 3)) throw Error('Invalid single answer')
  if (q.type === 'multi' && (!Array.isArray(q.answer) || q.answer.length < 2 || new Set(q.answer).size !== q.answer.length || q.answer.some(i => !Number.isInteger(i) || i < 0 || i > 3))) throw Error('Invalid multi answer')
  for (const response of responses) {
    const result = await sandbox.exports.grade({}, { ...q, answer: JSON.stringify(q.answer) }, response, 'AI Engineering')
    const expected = q.type === 'single' ? Number(typeof response === 'number' && response === q.answer)
      : Number(response.length === q.answer.length && q.answer.every(i => response.includes(i)))
    if (result.correct !== expected || result.score !== expected) throw Error('Grading mismatch')
    checks++
  }
}
const path = YAML.parse(readFileSync(resolve(track, 'path.yaml'), 'utf8'))
const lessonIDs = path.chapters.flatMap(c => c.lessons.map(l => l.id))
for (const row of detail) for (const lesson of row.required_lessons)
  if (!lessonIDs.includes(lesson) || lessonIDs.indexOf(lesson) >= lessonIDs.indexOf(row.earliest_checkpoint)) throw Error('Prerequisite order: ' + lesson)
for (const lesson of plan) if (lessonIDs.filter(id => id === lesson.id).length !== 1) throw Error('New lesson duplicated')
const result = { passed: true, proposals: rows.length, projected_questions: allIDs.size, difficulty,
  exact_duplicate_stems: 0, duplicate_IDs: 0, actual_worker_grading_checks: checks,
  semantic_duplicate_review_checked_by_this_script: false, teaching_render_checked_by_this_script: false,
  worker_sha256: sha(source), question_applied: false, production_writes: 0,
  scope: 'In-memory projection, ID/prerequisite/exact-duplicate checks and actual grading function; no model-quality or semantic-uniqueness certification' }
writeFileSync(resolve(out, 'proposals20-map.json'), JSON.stringify({ scope: '109 pending ID replacements; not applied', rows }, null, 2) + '\n')
writeFileSync(resolve(out, 'proposals20-detail.json'), JSON.stringify(detail, null, 2) + '\n')
writeFileSync(resolve(out, 'proposals20-checks.json'), JSON.stringify(result, null, 2) + '\n')
console.log(JSON.stringify(result))
