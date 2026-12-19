import type {
  HealthResponse,
  RunDetails,
  RunFilters,
  RunsResponse,
} from '../types/run'

const API_BASE = '/api'

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`)

  if (!response.ok) {
    let message = `Request failed: ${response.status}`

    try {
      const body = await response.json()
      message = body.detail ?? message
    } catch {
      // Keep the default error message.
    }

    throw new Error(message)
  }

  return response.json() as Promise<T>
}

export function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>('/health')
}

export function getRuns(
  filters: RunFilters = {},
  limit = 50,
  offset = 0,
): Promise<RunsResponse> {
  const params = new URLSearchParams()

  params.set('limit', String(limit))
  params.set('offset', String(offset))

  if (filters.function) {
    params.set('function', filters.function)
  }

  if (filters.experiment) {
    params.set('experiment', filters.experiment)
  }

  if (filters.status) {
    params.set('status', filters.status)
  }

  filters.tags?.forEach((tag) => {
    params.append('tags', tag)
  })

  return request<RunsResponse>(`/runs?${params.toString()}`)
}

export function getRun(runId: string): Promise<RunDetails> {
  return request<RunDetails>(`/runs/${encodeURIComponent(runId)}`)
}