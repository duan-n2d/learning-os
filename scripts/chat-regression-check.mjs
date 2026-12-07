// Check fixed synthetic prompts against privately stored candidate answers.
// Input is JSONL {id, answer}; output contains case IDs and counts, never answer text.
import { readFileSync } from 'node:fs'

if (process.argv.length !== 3) {
  console.error('Usage: node scripts/chat-regression-check.mjs <private-answers.jsonl>')
  process.exit(2)
}
const cases = JSON.parse(readFileSync(new URL('../evaluation/chat-regression-cases.json', import.meta.url), 'utf8'))
const replies = new Map()
for (const line of readFileSync(process.argv[2], 'utf8').split(/\r?\n/)) {
  if (!line.trim()) continue
  const { id, answer } = JSON.parse(line)
  if (typeof id !== 'string' || typeof answer !== 'string' || replies.has(id)) throw new Error('Invalid or duplicate answer ID')
  replies.set(id, answer.toLocaleLowerCase('vi'))
}
const result = cases.map((item) => {
  const answer = replies.get(item.id)
  if (!answer) return { id: item.id, status: 'missing' }
  const missing = item.must_include.filter((term) => !answer.includes(term.toLocaleLowerCase('vi')))
  const forbidden = item.must_avoid.filter((term) => answer.includes(term.toLocaleLowerCase('vi')))
  return { id: item.id, status: missing.length || forbidden.length ? 'review' : 'heuristic-pass', missing_count: missing.length, forbidden_count: forbidden.length }
})
console.log(JSON.stringify({ total: result.length, heuristic_pass: result.filter((r) => r.status === 'heuristic-pass').length, cases: result }, null, 2))
if (result.some((r) => r.status !== 'heuristic-pass')) process.exitCode = 1
