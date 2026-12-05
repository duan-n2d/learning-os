export interface ScopedQuestion {
  id: string
  domain: string
  type: string
  difficulty: number
}
export interface AssessmentScope {
  id: string
  track_id: string
  title: string
  stage: string
  kind: 'chapter' | 'stage'
  lesson_id: string
  optional: boolean
  minutes: number
  pass_pct: number
  targets: Record<string, number>
  domain_pass_pct: Record<string, number>
  required_lessons: string[]
  questions: ScopedQuestion[]
}
export interface AssessmentAvailability extends Omit<AssessmentScope, 'questions'> {
  pool_size: number
  available: number
  required_count: number
  shortfalls: { domain: string; need: number; available: number }[]
  unpublished_lessons: string[]
  unfinished_lessons: string[]
  ready: boolean
}
export interface AssessmentSnapshot extends Omit<AssessmentScope, 'questions'> {
  version: 1
  question_ids: string[]
  selected_questions: ScopedQuestion[]
  created_at: number
}
