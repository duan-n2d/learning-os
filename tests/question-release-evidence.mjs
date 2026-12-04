// Bind earlier UI receipts to the exact question records selected for release.
import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { parse } from 'yaml'
const root = process.argv[2]
assert(root)
const reportPath = 'docs/releases/2026-12-04-question-revisions.json'
const report = JSON.parse(readFileSync(reportPath, 'utf8'))
const sha = b => createHash('sha256').update(b).digest('hex')
const receipts = []
for (const bank of ['llm-basics', 'rag']) {
  const batch = bank === 'rag' ? 'rag-question-review' : 'llm-question-review'
  const src = `content/tracks/ai-eng/questions/${bank}.yaml`
  const raw = readFileSync(`${root}/${src}`), reviewed = parse(raw.toString('utf8'))
  const released = parse(readFileSync(src, 'utf8'))
  const receiptPath = `content/tracks/ai-eng/practice/runtime-evidence/${batch}/check.json`
  const receiptRaw = readFileSync(`${root}/${receiptPath}`), receipt = JSON.parse(receiptRaw)
  assert.equal(receipt.passed, true)
  const rows = []
  for (const revision of report.changed.filter(r => r.bank === bank)) {
    const q = released.questions.find(q => q.stem === revision.stem)
    const reviewedQ = reviewed.questions[revision.reviewed_number - 1]
    for (const field of ['stem', 'type', 'difficulty', 'options', 'answer', 'explanation']) assert.deepEqual(q[field], reviewedQ[field])
    const presentations = receipt.rows.filter(r => r.id === revision.id)
    assert.equal(presentations.length, 3)
    assert(presentations.every(r => r.source_text_matched && !r.page_overflow))
    rows.push(...presentations.map(r => ({ id: r.id, mode: r.mode })))
  }
  receipts.push({ bank, receipt: receiptPath, receipt_sha256: sha(receiptRaw), reviewed_bank_sha256: sha(raw), rows })
}
report.historical_ui = { exact_released_records_matched: report.changed.length, presentations: receipts.reduce((n,r) => n + r.rows.length, 0), receipts, scope: 'Earlier desktop/mobile/dark fixture runs; selected records match the released text and answers. Not a new production browser run.' }
writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n')
console.log(JSON.stringify({ records: report.changed.length, presentations: report.historical_ui.presentations }))
