export type RunStatus = string

export interface RunSummary {
  run_id: string
  function: string
  experiment: string
  status: RunStatus
  duration_sec: number
  timestamp: string
  parent_run_id: string | null
  tags: string[]
}

export interface RunDetails extends RunSummary {
  inputs: Record<string, unknown>
  metrics: Record<string, unknown>
  artifacts: Record<string, string>[]
  other: Record<string, unknown>
  capture_info: Record<string, unknown>
}

export interface RunsResponse {
  runs: RunSummary[]
  limit: number
  offset: number
  has_more: boolean
}

export interface HealthResponse {
  status: 'healthy' | 'unhealthy'
  database: 'available' | 'unavailable'
}

export interface RunFilters {
  function?: string
  experiment?: string
  status?: RunStatus
  tags?: string[]
}