import assert from 'node:assert/strict'
import { test } from 'node:test'
import { countIssues, startCardErrors, startLessonErrors } from '../scripts/content-quality.mjs'

const kinds = (field, text) => countIssues(field, text).map(([kind]) => kind)

test('flags glued words, editor notes and explanations that name an option by number', () => {
  assert.deepEqual(kinds('body', 'Mai,người dẫn nhóm'), ['glued'])
  assert.deepEqual(kinds('body', 'không dùng làm distractor'), ['editor-note'])
  assert.deepEqual(kinds('explanation', 'Phương án 2 lọc sai thời gian.'), ['option-by-number'])
})

test('leaves numbers, times, links, code, phonetics and ordinary punctuation alone', () => {
  for (const text of ['1,000 và 3.14 lúc 8:30', '[bài](/library/de/negation,nicht)', '`select,from`', 'đọc /ʃtaːt,ʃtat/ nhé', 'Một, hai, ba; bốn.', 'lan.tran@example.com']) assert.deepEqual(countIssues('body', text), [], text)
  assert.deepEqual(kinds('body', 'Chọn phương án 2 trong hai cách'), [])
})

test('a beginner step or card needs two examples with their meaning', () => {
  const check = [{}, {}, {}], x = { text: 'Hallo!', vi: 'Chào!' }
  assert.equal(startLessonErrors({ steps: [{ title: 'a', examples: [x, x] }, { title: 'b', sounds: [x, x] }], check }).length, 0)
  assert.equal(startLessonErrors({ steps: [{ title: 'a', examples: [x] }], check: [] }).length, 2)
  assert.equal(startCardErrors({ front: 'Hallo', example: 'Hallo! (Chào!)', extra: { examples: ['Hallo, Anna! (Chào Anna!)'] } }).length, 0)
  assert.equal(startCardErrors({ front: 'Hallo', example: 'Hallo!' }).length, 2)
})
