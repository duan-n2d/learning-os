export interface D1Usage {
  status: 'ok' | 'unconfigured' | 'unavailable'
  day: string
  checked_at: number | null
  stale: boolean
  reads: number | null
  writes: number | null
  read_limit: number
  write_limit: number
  level: 'unknown' | 'normal' | 'warning' | 'critical' | 'exceeded'
  reset_at: string
}
