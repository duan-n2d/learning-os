// Prepare and audit a bounded release without importing the unfinished curriculum.
import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { parse, stringify } from 'yaml'

if (process.argv[2] === '--generate-seed') {
  // Run the unchanged SQL generator, replacing only root lookup and its write/execute tail.
  // No Wrangler invocation or local/remote database mutation in this mode.
  const script = readFileSync('scripts/seed.mjs', 'utf8')
  const marker = "if (mode === 'check') process.exit(0)"
  assert(script.includes(marker))
  const prefix = script.slice(0, script.indexOf(marker)).replace("const ROOT = join(import.meta.dirname, '..')", 'const ROOT = process.cwd()')
  // A temporary sibling preserves package resolution for the yaml import.
  const { unlinkSync } = await import('node:fs')
  const temp = 'scripts/.card-release-generator.mjs'
  try {
    writeFileSync(temp, prefix + "\nwriteFileSync(join(ROOT, '.seed.sql'), sql.join('\\n') + '\\n')\n")
    execFileSync(process.execPath, [temp], { stdio: 'inherit' })
  } finally { unlinkSync(temp) }
  process.exit(0)
}

const base = 'ba65249eb0d5abd80261272e9e0c61af520106ff'
const path = 'content/tracks/ai-eng/decks/ai-llm-rag.yaml'
const reportPath = 'docs/releases/2026-12-04-card-revisions.json'
const hash = b => createHash('sha256').update(b).digest('hex')
const id = (deck, front) => 's_' + createHash('sha1').update([deck, front.trim()].join('\0')).digest('hex').slice(0,16)
const original = parse(execFileSync('git', ['show', `${base}:${path}`], { encoding: 'utf8' }))
let report
if (process.argv[2] === '--prepare') {
  const source = process.argv[3]
  assert(source)
  const root = `${source}/content/tracks/ai-eng`
  const receiptRoot = `${root}/practice/runtime-evidence/b3-card-review`
  const read = name => JSON.parse(readFileSync(`${receiptRoot}/${name}`))
  const review = read('review.json'), check = read('check.json'), native = read('native-references.json')
  const bindings = read('phase-bindings.json')
  assert(check.passed && native.passed && bindings.passed)
  assert.equal(hash(readFileSync(`${receiptRoot}/check.json`)), bindings.check_sha256)
  assert.equal(hash(readFileSync(`${receiptRoot}/native-references.json`)), bindings.native_sha256)
  const reviewedRaw = readFileSync(`${source}/${path}`)
  assert.equal(hash(reviewedRaw), review.source_sha256['decks/ai-llm-rag.yaml'])
  assert.equal(hash(reviewedRaw), native.source_sha256['decks/ai-llm-rag.yaml'])
  const reviewed = parse(reviewedRaw.toString('utf8'))
  const excluded = new Set([...read('pending-fronts.json').rows.map(r => r.old_id),
    ...read('semantic-candidates.json').rows.flatMap(r => [r.keep.id, r.candidate.id])])
  const migration = readFileSync(`${root}/card-migration-map.md`, 'utf8')
  for (const value of migration.matchAll(/s_[a-f0-9]{16}/g)) excluded.add(value[0])
  report = { base, path, changed: [], skipped: [], historical_evidence: {
    check_sha256: bindings.check_sha256, native_sha256: bindings.native_sha256,
    reviewed_deck_sha256: hash(reviewedRaw), limitations: native.limits,
    scope: 'Earlier React fixture renders, not a new production browser run; no provider quality claim.'
  }, identity_changes: 0 }
  for (const card of original.cards) {
    const key = id(original.id, card.front)
    const next = reviewed.cards.find(c => c.front === card.front)
    if (excluded.has(key) || !next) {
      report.skipped.push({ id: key, front: card.front, reason: excluded.has(key) ? 'Pending migration/front/semantic decision' : 'No reviewed record at the same identity' })
      continue
    }
    const row = review.rows.find(r => r.id === key)
    assert.deepEqual(row.after, next)
    const ui = check.rows.filter(r => r.id === key)
    assert.equal(ui.length, 3)
    assert(ui.every(r => r.source_meaning_example_match && !r.front_back_overflow))
    const fields = ['back', 'example'].filter(f => JSON.stringify(card[f]) !== JSON.stringify(next[f]))
    if (!fields.length) continue
    for (const f of fields) card[f] = next[f]
    report.changed.push({ id: key, front: card.front, fields, review_note: row.review_note,
      expected: structuredClone(card), presentations: ui.map(r => r.mode) })
  }
  assert(report.changed.length > 0)
  writeFileSync(path, stringify(original, { lineWidth: 110 }))
} else report = JSON.parse(readFileSync(reportPath))

// Compare every pre-existing content file, including every deck/question identity.
const files = execFileSync('git', ['ls-tree', '-r', '--name-only', base, 'content'], { encoding: 'utf8' }).trim().split('\n')
const raw = execFileSync('git', ['cat-file', '--batch'], { input: files.map(p => `${base}:${p}\n`).join(''), maxBuffer: 32e6 })
let offset = 0, cards = 0, questions = 0
for (const file of files) {
  const end = raw.indexOf(10, offset), size = Number(raw.subarray(offset, end).toString().split(' ')[2])
  const prior = raw.subarray(end+1, end+1+size).toString('utf8')
  offset = end + size + 2
  const current = readFileSync(file, 'utf8')
  if (file !== path) assert.equal(current.replaceAll('\r\n','\n'), prior.replaceAll('\r\n','\n'), file)
  if (/\/(decks|questions)\/.*\.yaml$/.test(file)) {
    const before = parse(prior), after = parse(current)
    if (before.cards) {
      cards += before.cards.length
      assert.deepEqual(after.cards.map(c => id(after.id, c.front)), before.cards.map(c => id(before.id, c.front)))
    }
    if (before.questions) {
      questions += before.questions.length
      assert.deepEqual(after, before)
    }
  }
  if (file === path) {
    const before = parse(prior), after = parse(current)
    assert.deepEqual({...after,cards:[]}, {...before,cards:[]})
    for (const [i, card] of after.cards.entries()) {
      const revision = report.changed.find(r => r.id === id(after.id, card.front))
      if (!revision) assert.deepEqual(card, before.cards[i])
      else {
        assert.deepEqual(card, revision.expected)
        assert.deepEqual({...card,back:null,example:null}, {...before.cards[i],back:null,example:null})
      }
    }
  }
}
report.audit = { passed: true, content_files_compared: files.length, cards_compared: cards,
  questions_compared: questions, card_ids_added_removed_changed: 0, question_changes: 0,
  changed_cards: report.changed.length, source_sha256: hash(readFileSync(path)),
  historical_presentations_bound: report.changed.length * 3 }
writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n')
console.log(JSON.stringify(report.audit))
