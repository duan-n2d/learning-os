// Actual worker functions, source pool, in-memory D1 adapter. No browser or real DB writes.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs'
import { createHash, webcrypto } from 'node:crypto'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { stripTypeScriptTypes } from 'node:module'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import { parse } from 'yaml'

const here = dirname(fileURLToPath(import.meta.url)), root = resolve(here, '..'), repo = resolve(here, '../../../..')
const sha = x => createHash('sha256').update(x).digest('hex')
const sid = (...parts) => 's_' + createHash('sha1').update(parts.join('\0')).digest('hex').slice(0, 16)
const worker = readFileSync(resolve(repo, 'worker/exam.ts'), 'utf8')
const util = readFileSync(resolve(repo, 'worker/util.ts'), 'utf8')
const plan = readFileSync(resolve(repo, 'worker/plan.ts'), 'utf8')
const trackText = readFileSync(resolve(root, 'track.yaml'), 'utf8'), track = parse(trackText)
const pathText = readFileSync(resolve(root, 'path.yaml'), 'utf8'), path = parse(pathText)
const hashes = { 'track.yaml': sha(trackText), 'path.yaml': sha(pathText) }, pool = []
for (const name of readdirSync(resolve(root, 'questions')).filter(n => n.endsWith('.yaml'))) {
  const source = readFileSync(resolve(root, 'questions', name)), doc = parse(source.toString('utf8'))
  hashes['questions/' + name] = sha(source)
  for (const row of doc.questions) pool.push({ id: sid(track.id, doc.domain, row.stem.trim()), domain: row.domain ?? doc.domain, type: row.type })
}
assert.equal(pool.length, 131)
assert.equal(new Set(pool.map(q => q.id)).size, 131)
function extract(text, name) {
  const body = text.match(new RegExp('(?:export )?(?:async )?function ' + name + '(?:<[^\\n]+>)?\\([\\s\\S]*?\\n\\}'))?.[0]
  assert.ok(body, name)
  return body.replace(/^export /, '')
}
const inserts = [], selects = []
let history = []
const env = { DB: { prepare(sql) { let args = []; return {
  bind(...values) { args = values; return this },
  async first() {
    assert.ok(sql.startsWith('SELECT id, name, kind, lang, exam FROM tracks'))
    assert.equal(args[0], track.id)
    return { ...track, exam: JSON.stringify(track.exam) }
  },
  async all() {
    selects.push(sql)
    assert.equal(args[0], track.id)
    if (sql.startsWith('SELECT id, domain, type FROM questions')) return { results: pool }
    if (sql.includes('FROM exam_answers')) return { results: history }
    throw new Error('Unexpected SELECT')
  },
  async run() { assert.ok(sql.includes('INSERT INTO exams')); inserts.push(args); return { success: true } },
} } } }
class HttpError extends Error { constructor(status, message) { super(message); this.status = status } }
const sandbox = { HttpError, crypto: webcrypto }
vm.createContext(sandbox)
const source = ['parseJson', 'clampInt', 'shuffle', 'uid'].map(n => extract(util, n))
  .concat(['loadTrack', 'apportion', 'createExam'].map(n => extract(worker, n)))
  .concat([extract(plan, 'toLesson')]).join('\n')
vm.runInContext(stripTypeScriptTypes(source + '\nglobalThis.runExam=createExam;globalThis.mapLesson=toLesson'), sandbox)
const run = async body => {
  await sandbox.runExam(env, { track_id: track.id, ...body })
  const a = inserts.at(-1)
  return { id: a[0], mode: a[2], title: a[3], ids: JSON.parse(a[4]), time_limit_s: a[5], pass_pct: a[6] }
}
const lessons = path.chapters.flatMap(c => c.lessons.map((l, i) => ({ ...l, chapter_id: c.id, position: i + 1 })))
assert.equal(lessons.length, 19)
const short = [], mapped = []
for (const lesson of lessons) {
  const result = await run({ mode: 'short', count: 10, domain: lesson.domain })
  assert.equal(result.ids.length, 10)
  assert.equal(result.time_limit_s, null)
  assert.ok(result.ids.every(id => pool.find(q => q.id === id).domain === lesson.domain))
  short.push({ lesson: lesson.id, domain: lesson.domain, selected: result.ids.length, time_limit_s: null, pass_pct: result.pass_pct })
  const row = { ...lesson, id: track.id + '--' + lesson.id, track_id: track.id, deck_id: lesson.deck,
    resources: JSON.stringify(lesson.resources ?? []), status: null, mastered_at: null, notes: 0 }
  const actual = sandbox.mapLesson(row)
  assert.equal(actual.learn_id, null)
  mapped.push({ lesson: lesson.id, learn_id: actual.learn_id, deck_id: actual.deck_id, domain: actual.domain })
}
const troubleshooting = await run({ mode: 'short', count: 10, domain: 'troubleshooting' })
assert.equal(troubleshooting.ids.length, 10)
assert.ok(troubleshooting.ids.every(id => pool.find(q => q.id === id).domain === 'troubleshooting'))
const mocks = [], expected = { platform: 3, ingestion: 9, transformation: 10, jobs: 7, cicd: 5, troubleshooting: 4, governance: 7 }
for (let i = 0; i < 2; i++) {
  const result = await run({ mode: 'long' })
  assert.equal(result.ids.length, 45)
  assert.equal(new Set(result.ids).size, 45)
  assert.equal(result.time_limit_s, 5400)
  assert.equal(result.pass_pct, 70)
  const counts = Object.fromEntries(track.exam.domains.map(d => [d.id, result.ids.filter(id => pool.find(q => q.id === id).domain === d.id).length]))
  assert.deepEqual(counts, expected)
  mocks.push({ ...result, counts })
}
history = [{ question_id: pool[0].id, correct: 0 }, { question_id: pool[1].id, correct: 1 }]
const prioritized = await run({ mode: 'short', count: 3 })
assert.ok(prioritized.ids.includes(pool[0].id))
assert.ok(!prioritized.ids.includes(pool[1].id))
let invalid
try { await run({ mode: 'short', domain: 'not-a-source-domain' }) } catch (e) { invalid = e }
assert.equal(invalid?.status, 400)
const positive = sandbox.mapLesson({ ...lessons[0], resources: '[]', guide: '[Bài giảng](/learn/databricks-de/delta-transaction-log)' })
assert.equal(positive.learn_id, 'databricks-de/delta-transaction-log')
const result = {
  passed: true, scope: 'Actual createExam/apportion/loadTrack/toLesson/util with source and an in-memory D1 adapter;not UI or live D1',
  source_sha256: hashes, worker_sha256: sha(worker), util_sha256: sha(util), plan_sha256: sha(plan),
  ui_source_sha256: Object.fromEntries(['src/screens/Tracks.tsx', 'src/screens/Today.tsx', 'src/screens/Tests.tsx'].map(p => [p, sha(readFileSync(resolve(repo, p)))])),
  short_tests: short, supplemental_troubleshooting_test: { selected: troubleshooting.ids.length, time_limit_s: troubleshooting.time_limit_s },
  mocks, observed_mock_overlap: mocks[0].ids.filter(id => mocks[1].ids.includes(id)).length,
  mapped_lessons: mapped, source_linked_learns: 0, positive_guide_link_control: positive.learn_id,
  history_priority_verified: true, invalid_domain_status: 400, fake_exam_inserts: inserts.length,
  real_database_writes: 0, browser_verified: false, seeded: false, deployed: false, full_track_complete: false,
}
writeFileSync(resolve(here, 'runtime-evidence/path-exam-check.json'), JSON.stringify(result, null, 2) + '\n')
console.log(JSON.stringify({ passed: true, path_lessons_checked: short.length, mock_counts: expected,
  mock_seconds: 5400, source_linked_learns: 0, observed_mock_overlap: result.observed_mock_overlap, real_database_writes: 0 }))
