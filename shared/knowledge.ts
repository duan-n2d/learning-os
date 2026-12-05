export interface KnowledgeSource {
  reviewed?: boolean
  id: string
  title: string
  url: string | null
  track_id: string | null
  revision: number
  created_at: number
  updated_at: number
}
export interface KnowledgeDocument extends KnowledgeSource { body: string }
export interface KnowledgeHit {
  source_id: string
  title: string
  revision: number
  position: number
  body: string
  url: string | null
}
export interface BrainResult {
  learning_sources?: import('./learning').LearningHit[]
  answer: string
  sources: KnowledgeHit[]
  trace: { tool: string; summary: string }[]
  provider: string
  mode: 'local' | 'cloud'
  stopped_by_limit: boolean
}
export interface KnowledgeImportJob {
  id: string
  url: string
  final_url: string | null
  track_id: string | null
  status: 'queued' | 'fetching' | 'review' | 'saved' | 'failed'
  title: string
  body: string
  error: string | null
  attempts: number
  source_id: string | null
  created_at: number
  updated_at: number
}
export type KnowledgeQueueMessage = { job_id: string } | { vector_source_id: string }
export interface SemanticStatus {
  enabled: boolean
  available: boolean
  cleanup_available?: boolean
  model: string
  ready: number
  queued: number
  failed: number
  sources: number
}
