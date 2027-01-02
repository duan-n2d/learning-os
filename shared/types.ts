// Types shared by the Worker API and the React client.

export type TrackKind = 'language' | 'tech' | 'cert'
export type QuestionType = 'single' | 'multi' | 'text' | 'essay'
export type ExamMode = 'short' | 'long'

export interface ExamDomain { id: string; name: string; weight: number }
export interface ExamBlueprint {
  title: string
  questions: number
  minutes: number
  pass_pct: number
  domains: ExamDomain[]
}

export interface Track {
  id: string
  kind: TrackKind
  name: string
  description: string
  lang: string | null
  exam: ExamBlueprint | null
}

export interface TrackSummary extends Track {
  cards: number
  due: number
  new_available: number
  questions: number
  learn_total: number
  has_plan: boolean
  learn_done: number
  lessons_total: number
  lessons_mastered: number
  lessons_learning: number
}

export interface DeckSummary {
  id: string
  track_id: string
  name: string
  description: string
  cards: number
  due: number
  new_cards: number
}

export interface Card {
  id: string
  deck_id: string
  front: string
  back: string
  reading: string | null
  han_viet: string | null
  example: string | null
  tags: string[]
  source: string
  suspended: boolean
  due: number | null
  state: number | null
}

export interface ReviewCard extends Card {
  extra: WordExtra | null
  track_id: string
  track_name: string
  lang: string | null
  /** Next due time (ms) for ratings 1..4 */
  preview: Record<1 | 2 | 3 | 4, number>
}

export interface DomainStat {
  id: string
  name: string
  questions: number
  attempts: number
  correct: number
}

export interface TrackDetail {
  track: Track
  decks: DeckSummary[]
  domains: DomainStat[]
  exams: ExamSummary[]
  concepts: ConceptSummary[]
}

export interface AiProvider {
  id: string                       // gemini | groq | openrouter | workers
  label: string
  model: string                    // model in use
  default_model: string
  configured: boolean              // usable now (key + model, or Workers AI binding present)
  key_source: 'env' | 'app' | null // where the key comes from; 'app' = entered in Settings
  key_hint: string | null          // last 4 chars, e.g. "…a1B2"; the key itself is never returned
  signup_url: string               // where to get a free key
}

export interface AiStatus {
  providers: AiProvider[]          // in the order they are tried
  calls_today: number
  errors_today: number
  workers_available: boolean
}

export interface AiTestResult { ok: boolean; ms: number; model: string; reply?: string; error?: string }

/** Question as shown to the learner (answer hidden until graded). */
export interface ExamQuestion {
  id: string
  domain: string
  type: QuestionType
  stem: string
  options: string[] | null
  difficulty: number
  concepts?: { id: string; title: string }[]
  // Present only after grading
  answer?: unknown
  explanation?: string
}

export interface ExamAnswer {
  question_id: string
  response: unknown
  flagged: boolean
  correct: boolean | null
  score: number | null
  feedback: string | null
}

export interface ExamResult {
  pct: number
  passed: boolean
  domains: { id: string; name: string; score: number; max: number }[]
  mistakes_added: number
}

export interface Exam {
  scope?: import('./assessment').AssessmentSnapshot | null
  id: string
  track_id: string
  track_name: string
  lang: string | null
  mode: ExamMode
  title: string
  time_limit_s: number | null
  pass_pct: number
  started_at: number
  submitted_at: number | null
  deadline: number | null
  server_now: number
  questions: ExamQuestion[]
  answers: ExamAnswer[]
  score: number | null
  max_score: number | null
  result: ExamResult | null
  domain_names: Record<string, string>
}

export interface ExamSummary {
  id: string
  track_id: string
  track_name: string
  mode: ExamMode
  title: string
  started_at: number
  submitted_at: number | null
  score: number | null
  max_score: number | null
  pct: number | null
  passed: boolean | null
  count: number
}

export interface EssayAttempt {
  exam_id: string
  submitted_at: number
  score: number | null
  response: string
}

export interface CheckResult {
  correct: boolean | null
  score: number | null
  feedback: string | null
  answer: unknown
  explanation: string
}

export interface BankQuestion {
  id: string
  domain: string
  type: QuestionType
  stem: string
  options: string[] | null
  answer: unknown
  explanation: string
  difficulty: number
  source: string
  attempts: number
  correct: number
}

export type Theme = 'system' | 'light' | 'dark'

export interface Settings {
  new_per_day: number
  desired_retention: number
  session_minutes: number
  theme: Theme
}

// ---------- Learning path ----------
export type LessonStatus = 'todo' | 'learning' | 'mastered'

export interface Resource { title: string; url: string }

export interface Lesson {
  id: string
  chapter_id: string
  track_id: string
  position: number
  title: string
  minutes: number
  guide: string
  /** Linked step-by-step lecture, when this path lesson has one. */
  learn_id: string | null
  resources: Resource[]
  deck_id: string | null
  domain: string | null
  status: LessonStatus
  mastered_at: number | null
  notes: number
}

export interface Chapter { id: string; position: number; title: string; lessons: Lesson[] }

export interface TrackPath {
  track: Track
  chapters: Chapter[]
  current_lesson_id: string | null
}

// ---------- Notes ----------
export interface Note {
  id: string
  track_id: string | null
  lesson_id: string | null
  session_id: string | null
  kind: 'quick' | 'long'
  title: string
  body: string
  created_at: number
  updated_at: number
  lesson_title: string | null
  track_name: string | null
}

// ---------- Focus sessions ----------
export interface FocusSession {
  id: string
  track_id: string | null
  lesson_id: string | null
  planned_min: number
  extra_min: number
  started_at: number
  ended_at: number | null
  ended_early: boolean
  server_now: number
  lesson: Lesson | null
  track_name: string | null
  chapter_title: string | null
  note: Note | null
}

// ---------- Goals ----------
export interface Goal { id: string; track_id: string | null; title: string; target_date: string; days_left: number }

// ---------- Today ----------
export type PlanStep =
  | { kind: 'review'; minutes: number; due: number; new_cards: number; by_track: { track_id: string; name: string; count: number }[] }
  | { kind: 'lesson'; minutes: number; lesson: Lesson; track_name: string; chapter_title: string; chapter_position: number }
  | { kind: 'test'; minutes: number; track_id: string; track_name: string; domain: string; domain_name: string; count: number; last: { correct: number; total: number } | null }

export interface Today {
  date: string           // YYYY-MM-DD
  weekday: number        // 1 = Monday … 7 = Sunday
  minutes: number        // estimated total for tonight's plan
  plan: PlanStep[]
  open_note: Note | null
  active_session: { id: string; lesson_title: string | null; ends_at: number } | null
  goal: Goal | null
  week: { days: number; minutes: number }
  today_minutes: number
  session_minutes: number
  has_content: boolean
}

// ---------- Weekly review ----------
export interface WeekRow { track_id: string; name: string; minutes: number[] } // 7 entries, Monday first

export interface Week {
  week_start: string
  week_end: string
  prev: string
  next: string | null
  rows: WeekRow[]
  practice_attempts: number
  totals: { minutes: number; days: number; cards: number; lessons_mastered: number; answers: number }
  performance: {
    current: { correct: number; attempted: number; review_passes: number; review_lapses: number }
    previous: { correct: number; attempted: number; review_passes: number; review_lapses: number }
  }
  answers: { fast?: string; stuck?: string; next?: string }
  updated_at: number | null
}

// ---------- Reading library ----------
export type ArticleSource = 'seed' | 'upload' | 'user'

export interface ArticleSummary {
  id: string             // <track_id>/<slug>
  track_id: string
  track_name: string
  slug: string
  title: string
  summary: string
  category: string
  level: string | null
  minutes: number | null
  position: number
  tags: string[]
  source: ArticleSource
  read: boolean
  updated_at: number
}

export interface ArticleConcept {
  id: string
  title: string
  kind: string
  role: string
}

export interface Article extends ArticleSummary {
  body: string
  concepts: ArticleConcept[]
  prev: { id: string; title: string } | null
  next: { id: string; title: string } | null
}

// ---------- Uploaded content ----------
export type UploadKind = 'cards' | 'questions' | 'article'

export interface ImportRecord {
  id: string
  filename: string
  kind: UploadKind
  format: string
  size: number
  counts: { added?: number; skipped?: number; decks_created?: number }
  created_at: number
}

export interface UploadPreview {
  kind: UploadKind
  format: string
  total: number           // items found in the file
  valid: number           // items that can be added
  duplicates: number      // already in the track, will be skipped
  warnings: string[]
  errors: string[]
  sample: { title: string; detail: string }[]
  needs: { track: boolean; deck: boolean; domain: boolean }
}

/** Optional rich data on a vocabulary card. */
export interface WordExtra {
  pos?: string
  def_en?: string
  examples?: string[]
  collocations?: string[]
  synonyms?: string[]
  antonyms?: string[]
  family?: string[]
  tip?: string
  /** Word-for-word meaning, only where it differs from what a Vietnamese speaker would say. */
  literal?: string
  /** The situation the chunk belongs to. */
  use?: string
}

export interface WordCard extends Card {
  track_id: string
  track_name: string
  lang: string
  deck_name: string
  extra: WordExtra | null
  /** due = a review is owed; new = never studied */
  kind: 'due' | 'new'
}

export interface WordBatch {
  words: WordCard[]
  due_total: number
  new_total: number
  reviewed_today: number
  /** The course this batch was drawn from. */
  track: string | null
  tracks: { id: string; name: string; lang: string }[]
}

export interface WordLookupResult {
  front: string
  back: string
  reading: string | null
  han_viet: string | null
  example: string
  context_note: string
  common_mistake: string
  extra: WordExtra | null
  existing: { id: string; deck_id: string } | null
}

// ---------- Step-by-step lessons ----------
export interface LearnNode {
  id: string
  label: string
  kind?: string
  x: number
  y: number
}
export interface LearnEdge {
  id: string
  from: string
  to: string
  label?: string
}
/** Something the learner can hear: a letter, a word, a chunk or a sentence. */
export interface LearnExample {
  text: string
  vi: string
  literal?: string
  reading?: string
  /** What the device voice reads when it differs from `text`. */
  say?: string
}
export interface LearnStep {
  title: string
  tag: string | null
  body: string
  key: string | null
  note: string | null
  show: string[] | null
  flow: string[]
  focus: string[]
  /** Full examples with a translation. */
  examples?: LearnExample[]
  /** Letters or single words shown as a grid to tap and hear. */
  sounds?: LearnExample[]
}
export interface LearnCheck {
  q: string
  options: string[]
  answer: number
  why: string
}
export interface LearnSummary {
  id: string
  track_id: string
  track_name: string
  slug: string
  chapter: string
  position: number
  title: string
  level: string | null
  minutes: number
  summary: string
  steps: number
  /** Furthest step reached (0-based), 0 when never opened. */
  step: number
  done: boolean
  started: boolean
  quiz_score: number | null
}
export interface LearnLesson extends LearnSummary {
  learn: string[]
  diagram: { nodes: LearnNode[]; edges: LearnEdge[] } | null
  stepList: LearnStep[]
  check: LearnCheck[]
  checked: number[]
  prev: { id: string; title: string } | null
  next: { id: string; title: string } | null
}

// ---- 30-day plan and measured progress ----
export interface MonthTargets {
  words: number
  mastered: number
  lessons: number
  quiz_pct: number
  mock_pct: number
  active_days: number
}
export interface MonthWeek {
  title: string
  goal: string
  lessons: string[]
  decks: string[]
  daily: string[]
  checkpoint: string
}
export interface MonthPlan {
  title: string
  daily_minutes: number
  targets: MonthTargets
  outcomes: string[]
  weeks: MonthWeek[]
}
export interface MonthMetric {
  key: keyof MonthTargets
  label: string
  unit: string
  actual: number | null
  target: number
  /** 0..1, capped */
  ratio: number
}
export interface MonthReport {
  assessment_stage?: string | null
  available_stages?: string[]
  track_id: string
  track_name: string
  plan: MonthPlan | null
  /** Epoch ms of day 1; null until the learner starts or studies. */
  start: number | null
  explicit_start: boolean
  day: number
  days_left: number
  metrics: MonthMetric[]
  overall: number
  verdict: 'done' | 'on_track' | 'behind' | 'not_started'
  /** Zero-based day offsets (from start) with any study. */
  active: number[]
  mock: { count: number; first: number | null; latest: number | null; best: number | null }
  words_today: number
  /** Step-lesson slugs finished. */
  lessons_done: string[]
  lessons: { slug: string; title: string; done: boolean }[]
  decks: { id: string; name: string; cards: number; seen: number }[]
}

// ---- AI chat bubble ----
export interface ChatThread {
  id: string
  title: string
  track_id: string | null
  created_at: number
  updated_at: number
  messages: number
    summary?: string
    summary_updated_at?: number | null
}
export interface ChatMessage {
  id: number
  thread_id: string
  role: 'user' | 'assistant'
  content: string
  created_at: number
  provider?: string | null
  model?: string | null
  prompt_version?: string | null
  latency_ms?: number | null
  lesson_citation?: import('./lesson-chat').LessonChatCitation | null
  lesson_citations?: import('./lesson-chat').LessonChatCitation[]
  feedback_rating?: 'up' | 'down' | null
  feedback_reason?: string | null
  eval_consent?: number | null
}
export interface ChatThreadFull extends ChatThread {
  has_more?: boolean
  list: ChatMessage[]
}
export interface ChatFeedback {
  message_id: number
  rating: 'up' | 'down'
  reason: string | null
  eval_consent: boolean
}
export interface ChatSaveResult {
  kind: 'cards' | 'lesson'
  added?: number
  skipped?: number
  deck_id?: string
  article_id?: string
  title?: string
}

// ---------- Shared concept graph ----------
export interface ConceptSummary {
  id: string
  title: string
  kind: string
  summary: string
  aliases: string[]
  evidence?: ConceptEvidence
}
export interface ConceptEvidence {
  status: 'needs_review' | 'developing' | 'demonstrated'
  correct_questions: number
  wrong_questions: number
  review_passes: number
  review_lapses: number
  updated_at: number
}
export interface ConceptEdge {
  from_id: string
  to_id: string
  type: 'prerequisite' | 'related' | 'specializes' | 'applies' | 'assesses' | 'practices'
  position: number
  title?: string
}
export interface ConceptContent {
  content_type: string
  content_id: string
  role: string
  title: string | null
  track_id: string | null
  track_name: string | null
}
export interface Concept extends ConceptSummary {
  edges: ConceptEdge[]
  content: ConceptContent[]
  practice: { track_id: string; track_name: string; questions: number }[]
}
