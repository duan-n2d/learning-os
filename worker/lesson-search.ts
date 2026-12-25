import { lessonSearchCourse, type LessonChatContext, type LessonSearchTrack, type LessonStepHit } from '../shared/lesson-chat'
import { formatLessonChatStep } from './lesson-chat'
import type { Env } from './util'

const common = new Set('ai and ban bai buoc cai cac cho co cua day duoc giai gi hay hoc how i la lam minh mot nay nhung nhu nao o of please tai the thi thich toi trong tu tuong va vi voi what which why you'.split(' '))

const fold = (text: string) => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replace(/đ/g, 'd').replace(/ß/g, 'ss')
const han = /^\p{Script=Han}/u
const tokens = /\p{Script=Han}+|(?:(?!\p{Script=Han})[\p{L}\p{N}])+/gu

function searchTerms(query: string) {
  const normalized = fold(query.slice(0, 400))
  const terms = [...new Set(normalized.match(tokens) ?? [])].filter((term) => term.length <= 48)
  const meaningful = terms.filter((term) => !common.has(term))
  return (meaningful.length ? meaningful : terms).slice(0, 12)
}

function stepExcerpt(body: string, terms: string[]) {
  const sections = body.trim().replace(/[*_`#>|]/g, '').split(/(?<=[.!?])\s+|(?<=[。！？])\s*|\n+/u)
  let best = ''
  let bestScore = -1
  for (const section of sections) {
    const text = section.trim()
    if (!text) continue
    const normalized = fold(text)
    const words = new Set(normalized.match(tokens) ?? [])
    const score = terms.filter((term) => han.test(term) ? normalized.includes(term) : words.has(term)).length
    if (score > bestScore) {
      best = text
      bestScore = score
    }
  }
  return best.length > 310 ? `${best.slice(0, 310).trimEnd()} …` : best
}

export async function searchLessonSteps(env: Env, query: string, track: LessonSearchTrack | null, omit?: LessonChatContext) {
  const terms = searchTerms(query)
  const course = omit ? lessonSearchCourse(omit.lesson_id) : null
  if (!terms.length || (omit && !course)) return []
  // HSK indexes individual Han characters, so a quoted phrase preserves their order within a query.
  const expression = terms.map((term) => `"${han.test(term) ? [...term].join(' ') : term}"`).join(' OR ')
  const scope = course ?? track
  const match = `${scope ? `scope : "${scope}" AND ` : ''}{lesson_title step_title body} : (${expression})`
  const { results } = await env.DB.prepare(`
    WITH hits AS MATERIALIZED (
      SELECT d.lesson_id, d.step_index, bm25(lesson_step_fts, 0.0, 1.5, 5.0, 1.0) AS score
      FROM lesson_step_fts JOIN lesson_step_documents d ON d.id = lesson_step_fts.rowid
      WHERE lesson_step_fts MATCH ?1 AND (?2 IS NULL OR d.lesson_id <> ?2 OR d.step_index <> ?3)
      ORDER BY score, d.lesson_id, d.step_index LIMIT 24
    )
    SELECT h.lesson_id, h.step_index, l.title, l.summary,
      json_extract(l.data, '$.steps[' || h.step_index || ']') AS step
    FROM hits h JOIN learn_lessons l ON l.id = h.lesson_id
    ORDER BY h.score, h.lesson_id, h.step_index
  `).bind(match, omit?.lesson_id ?? null, omit?.step_index ?? null).all<{
    lesson_id: string
    step_index: number
    title: string
    summary: string
    step: string | null
  }>()

  const counts = new Map<string, number>()
  const matches: { hit: LessonStepHit; evidence: NonNullable<ReturnType<typeof formatLessonChatStep>>['evidence'] }[] = []
  for (const row of results) {
    const count = counts.get(row.lesson_id) ?? 0
    const hitCourse = lessonSearchCourse(row.lesson_id)
    if (count >= 2 || !hitCourse || (course && hitCourse !== course)) continue
    const step = formatLessonChatStep(row, row.title, row.summary, row.step)
    if (!step) continue
    matches.push({ hit: { ...step.citation, excerpt: stepExcerpt(step.evidence.body, terms) }, evidence: step.evidence })
    counts.set(row.lesson_id, count + 1)
    if (matches.length === (omit ? 3 : 10)) break
  }
  return matches
}
