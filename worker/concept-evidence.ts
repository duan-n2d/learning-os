import type { ConceptEvidence } from '../shared/types'
import type { Env } from './util'

export interface EvidenceRow {
  concept_id: string
  source_type: 'question' | 'review'
  source_id: string
  positive: number
  observed_at: number
}

/** Only graded answers and reviews with a direct concept link count as evidence. */
export function summarizeEvidence(rows: EvidenceRow[]): Map<string, ConceptEvidence> {
  const groups = new Map<string, EvidenceRow[]>()
  for (const row of rows) {
    const group = groups.get(row.concept_id)
    if (group) group.push(row)
    else groups.set(row.concept_id, [row])
  }
  const result = new Map<string, ConceptEvidence>()
  for (const [id, events] of groups) {
    events.sort((a, b) => b.observed_at - a.observed_at || a.positive - b.positive)
    const questions = events.filter((e) => e.source_type === 'question')
    const reviews = events.filter((e) => e.source_type === 'review')
    const lastNegativeAt = events.find((e) => !e.positive)?.observed_at ?? -Infinity
    const positiveQuestions = new Set(questions.filter((e) => e.positive && e.observed_at > lastNegativeAt).map((e) => e.source_id))
    result.set(id, {
      status: !events[0].positive ? 'needs_review' : positiveQuestions.size >= 2 ? 'demonstrated' : 'developing',
      correct_questions: questions.filter((e) => e.positive).length,
      wrong_questions: questions.filter((e) => !e.positive).length,
      review_passes: reviews.filter((e) => e.positive).length,
      review_lapses: reviews.filter((e) => !e.positive).length,
      updated_at: events[0].observed_at,
    })
  }
  return result
}

export async function loadConceptEvidence(env: Env): Promise<Map<string, ConceptEvidence>> {
  const rows = await env.DB.prepare(`
    SELECT cc.concept_id, 'question' AS source_type, a.question_id AS source_id,
      a.correct AS positive, coalesce(e.submitted_at, a.answered_at) AS observed_at
    FROM exam_answers a JOIN exams e ON e.id=a.exam_id
    JOIN questions q ON q.id=a.question_id
    JOIN content_concepts cc ON cc.content_type='question' AND cc.content_id=q.id
    WHERE e.submitted_at IS NOT NULL AND a.correct IS NOT NULL AND q.type IN ('single','multi','text')
    UNION
    SELECT cc.concept_id, 'review', r.card_id, CASE WHEN r.rating>=3 THEN 1 ELSE 0 END, r.reviewed_at
    FROM review_log r JOIN content_concepts cc ON cc.content_type='card' AND cc.content_id=r.card_id
    UNION
    SELECT cc.concept_id, 'review', r.card_id, CASE WHEN r.rating>=3 THEN 1 ELSE 0 END, r.reviewed_at
    FROM review_log r JOIN cards c ON c.id=r.card_id AND c.source='mistake'
    JOIN content_concepts cc ON cc.content_type='question' AND cc.content_id=substr(c.id,3)
  `).all<EvidenceRow>()
  return summarizeEvidence(rows.results)
}
