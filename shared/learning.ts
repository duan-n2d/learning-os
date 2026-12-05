export interface LearningHit {
  type: 'article' | 'learn' | 'lesson' | 'deck' | 'question' | 'knowledge'
  id: string
  title: string
  body: string
  href: string
  track_id: string | null
  via: string[]
  revision?: number | null
}
export interface LinkConcept {
  id: string
  title: string
  summary: string
  aliases: string[]
  is_new: boolean
  role: 'explains' | 'practices' | 'assesses' | 'related'
  position: number
  quote: string
}
export interface LinkDraft {
  concepts: LinkConcept[]
  edges: { from: number; to: number; type: 'prerequisite' | 'related' }[]
  analyzed_chunks: number
  total_chunks: number
}
export interface LinkProposal {
  source_id: string
  revision: number
  state: 'analyzing' | 'ready' | 'approved' | 'rejected' | 'failed'
  mode: 'cloud' | 'local'
  provider: string
  error: string | null
  draft: LinkDraft | null
}
export interface ReviewRecommendation {
  type: 'card' | 'question'
  id: string
  title: string
  reason: string
  href: string
  concepts: { id: string; title: string }[]
  resources: LearningHit[]
}
