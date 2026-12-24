import { supportsLessonChat, type LessonChatCitation, type LessonChatContext } from '../shared/lesson-chat'
import type { LearnStep } from '../shared/types'
import { type Env, parseJson } from './util'

export function isLessonChatContext(value: unknown): value is LessonChatContext {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return false
  const { lesson_id, step_index } = value as Partial<LessonChatContext>
  return typeof lesson_id === 'string' && supportsLessonChat(lesson_id)
    && typeof step_index === 'number' && Number.isSafeInteger(step_index) && step_index >= 0
}

export function formatLessonChatStep(ref: LessonChatContext, title: string, summary: string, data: string | null) {
  const step = parseJson<Partial<LearnStep> | null>(data, null)
  if (!step || typeof step.title !== 'string' || typeof step.body !== 'string' || !step.body.trim()) return null
  const citation: LessonChatCitation = {
    lesson_id: ref.lesson_id, step_index: ref.step_index,
    lesson_title: title, step_title: step.title,
  }
  return {
    citation,
    evidence: {
      lesson_title: title.slice(0, 240), lesson_summary: summary.slice(0, 800),
      step_number: ref.step_index + 1, step_title: step.title.slice(0, 240),
      body: step.body.slice(0, 6000), takeaway: typeof step.key === 'string' ? step.key.slice(0, 500) : undefined,
    },
  }
}

export async function readLessonChatStep(env: Env, ref: LessonChatContext) {
  const row = await env.DB.prepare(`
    SELECT title, summary, json_extract(data, ?2) AS step
    FROM learn_lessons WHERE id = ?1
  `).bind(ref.lesson_id, `$.steps[${ref.step_index}]`).first<{ title: string; summary: string; step: string | null }>()
  return row ? formatLessonChatStep(ref, row.title, row.summary, row.step) : null
}
