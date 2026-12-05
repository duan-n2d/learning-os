export interface KnowledgeSource {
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
  answer: string
  sources: KnowledgeHit[]
  trace: { tool: string; summary: string }[]
  provider: string
  mode: 'local' | 'cloud'
  stopped_by_limit: boolean
}
