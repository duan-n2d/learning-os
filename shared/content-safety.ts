export const CONTENT_POLICY_VERSION = 'learning-content-v1'
export interface ContentReviewResult {
  verdict: 'allow' | 'review' | 'block'
  categories: string[]
  reason: string
  receipt: string | null
  checked_parts: number
  total_parts: number
}
