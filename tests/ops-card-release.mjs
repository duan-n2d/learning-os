// Bounded back/example release; never imports the unfinished track manifest.
import assert from 'node:assert/strict'
import { readFileSync, writeFileSync, readdirSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { parse, stringify } from 'yaml'

const base = '32973991c9058d872a97ca8608405f4c280d544d'
const reportPath = 'docs/releases/2026-12-04-ops-card-revisions.json'
const hash = b => createHash('sha256').update(b).digest('hex')
const id = (deck, front) => 's_' + createHash('sha1').update([deck, front.trim()].join('\0')).digest('hex').slice(0, 16)
const targets = ['ai-agents-mcp-graph', 'ai-career-llmops'].map(d => `content/tracks/ai-eng/decks/${d}.yaml`)
let report
if (process.argv[2] === '--prepare') {
  const source = process.argv[3]
  assert(source)
  const root = `${source}/content/tracks/ai-eng`
  const excluded = new Set([...readFileSync(`${root}/card-migration-map.md`, 'utf8').matchAll(/s_[a-f0-9]{16}/g)].map(m => m[0]))
  const semantic = `${root}/practice/runtime-evidence/card-semantic-review`
  const semanticBindings = {}
  for (const name of readdirSync(semantic).filter(n => /^ledger-\d+\.json$/.test(n)).sort()) {
    const raw = readFileSync(`${semantic}/${name}`)
    semanticBindings[name] = hash(raw)
    for (const row of JSON.parse(raw).pair_rows) {
      if (row.verdict !== 'distinct') {
        excluded.add(row.left.id)
        excluded.add(row.right.id)
      }
    }
  }
  report = { base, changed: [], skipped: [], historical_evidence: [], semantic_ledger_sha256: semanticBindings,
    scope: 'Existing cards only; back/example only; pending migration and semantic decisions excluded. Full track remains incomplete.' }
  for (const [index, path] of targets.entries()) {
    const stage = index === 0 ? 'b5' : 'b6'
    const evidence = `${root}/practice/runtime-evidence/${stage}-card-review`
    const load = n => JSON.parse(readFileSync(`${evidence}/${n}`))
    const review = load('review.json'), check = load('check.json'), native = load('native-references.json'), bindings = load('final-bindings.json')
    assert(check.passed && native.passed && bindings.passed)
    assert.equal(hash(readFileSync(`${evidence}/check.json`)), bindings.check_sha256)
    assert.equal(hash(readFileSync(`${evidence}/native-references.json`)), bindings.native_sha256)
    const sourceRaw = readFileSync(`${source}/${path}`)
    const relative = path.slice('content/tracks/ai-eng/'.length)
    assert.equal(hash(sourceRaw), review.source_sha256[relative])
    assert.equal(hash(sourceRaw), native.source_sha256[relative])
    const reviewed = parse(sourceRaw.toString('utf8'))
    const original = parse(execFileSync('git', ['show', `${base}:${path}`], { encoding: 'utf8' }))
    report.historical_evidence.push({ stage, path, review_sha256: hash(readFileSync(`${evidence}/review.json`)),
      check_sha256: bindings.check_sha256, native_sha256: bindings.native_sha256,
      source_sha256: hash(sourceRaw), limits: native.limits,
      render_scope: 'Historical React fixture desktop/mobile/dark renders; not a new production render or provider test.' })
    for (const card of original.cards) {
      const key = id(original.id, card.front)
      const next = reviewed.cards.find(c => c.front === card.front)
      if (excluded.has(key) || !next) {
        report.skipped.push({ id: key, front: card.front, path, reason: excluded.has(key) ? 'Pending migration or semantic decision' : 'No reviewed card at the same identity' })
        continue
      }
      const row = review.rows.find(r => r.id === key)
      assert(row)
      assert.deepEqual(row.after, next)
      const ui = check.rows.filter(r => r.id === key)
      assert.equal(ui.length, 3)
      assert(ui.every(r => r.source_meaning_example_match && !r.front_back_overflow))
      const fields = ['back', 'example'].filter(f => JSON.stringify(card[f]) !== JSON.stringify(next[f]))
      if (!fields.length) continue
      const before = structuredClone(card)
      for (const f of fields) card[f] = next[f]
      report.changed.push({ id: key, front: card.front, path, fields, review_note: row.review_note,
        before, expected: structuredClone(card), presentations: ui.map(r => r.mode) })
    }
    writeFileSync(path, stringify(original, { lineWidth: 110 }))
  }
  assert(report.changed.length > 0)
} else report = JSON.parse(readFileSync(reportPath))

const files = execFileSync('git', ['ls-tree', '-r', '--name-only', base, 'content'], { encoding: 'utf8' }).trim().split('\n')
const walk = dir => readdirSync(dir, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(`${dir}/${e.name}`) : [`${dir}/${e.name}`])
assert.deepEqual(walk('content').sort(), [...files].sort(), 'No additional or deleted curriculum files')
const raw = execFileSync('git', ['cat-file', '--batch'], { input: files.map(p => `${base}:${p}\n`).join(''), maxBuffer: 32e6 })
let offset = 0, cards = 0, questions = 0
for (const path of files) {
  const end = raw.indexOf(10, offset), size = Number(raw.subarray(offset, end).toString().split(' ')[2])
  const prior = raw.subarray(end + 1, end + 1 + size).toString('utf8')
  offset = end + size + 2
  const current = readFileSync(path, 'utf8')
  if (!targets.includes(path)) assert.equal(current.replaceAll('\r\n', '\n'), prior.replaceAll('\r\n', '\n'), path)
  if (/\/(decks|questions)\/.*\.yaml$/.test(path)) {
    const before = parse(prior), after = parse(current)
    if (before.cards) {
      cards += before.cards.length
      assert.deepEqual(after.cards.map(c => id(after.id, c.front)), before.cards.map(c => id(before.id, c.front)))
    }
    if (before.questions) { questions += before.questions.length; assert.deepEqual(after, before) }
    if (targets.includes(path)) {
      assert.deepEqual({ ...after, cards: [] }, { ...before, cards: [] })
      for (const [i, card] of after.cards.entries()) {
        const revision = report.changed.find(r => r.id === id(after.id, card.front))
        if (!revision) assert.deepEqual(card, before.cards[i])
        else {
          assert.deepEqual(before.cards[i], revision.before)
          assert.deepEqual(card, revision.expected)
          assert.deepEqual({ ...card, back: null, example: null }, { ...before.cards[i], back: null, example: null })
        }
      }
    }
  }
}
report.audit = { passed: true, content_files_compared: files.length, cards_compared: cards, questions_compared: questions,
  changed_cards: report.changed.length, card_ids_added_removed_changed: 0, question_changes: 0,
  target_sha256: Object.fromEntries(targets.map(p => [p, hash(readFileSync(p))])), historical_presentations_bound: report.changed.length * 3 }
writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n')
console.log(JSON.stringify(report.audit))
