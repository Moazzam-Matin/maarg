
import { useEffect, useState } from 'react'

import { getRun, getRuns } from '../../services/api'
import type { RunDetails, RunFilters, RunSummary } from '../../types/run'
import RunsFilters from './components/RunsFilters'
import RunsTable from './components/RunsTable'

function RunsPage() {
  const [runs, setRuns] = useState<RunSummary[]>([])
  const [selectedRun, setSelectedRun] = useState<RunSummary | null>(null)
  const [runDetails, setRunDetails] = useState<RunDetails | null>(null)
  const [detailsLoading, setDetailsLoading] = useState(false)
  const [detailsError, setDetailsError] = useState<string | null>(null)
  const [filters, setFilters] = useState<RunFilters>({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let isActive = true

    getRuns(filters)
      .then((response) => {
        if (isActive) {
          setRuns(response.runs)
          setError(null)
        }
      })
      .catch((err: unknown) => {
        if (isActive) {
          setError(
            err instanceof Error ? err.message : 'Failed to load runs.',
          )
        }
      })
      .finally(() => {
        if (isActive) {
          setLoading(false)
        }
      })

    return () => {
      isActive = false
    }
  }, [filters])

  useEffect(() => {
    if (!selectedRun) {
      return
    }

    let isActive = true

    getRun(selectedRun.run_id)
      .then((details) => {
        if (isActive) {
          setRunDetails(details)
        }
      })
      .catch((err: unknown) => {
        if (isActive) {
          setDetailsError(
            err instanceof Error
              ? err.message
              : 'Failed to load run details.',
          )
        }
      })
      .finally(() => {
        if (isActive) {
          setDetailsLoading(false)
        }
      })

    return () => {
      isActive = false
    }
  }, [selectedRun])

  function handleFiltersChange(nextFilters: RunFilters) {
    setLoading(true)
    setError(null)
    setSelectedRun(null)
    setRunDetails(null)
    setDetailsLoading(false)
    setDetailsError(null)
    setFilters(nextFilters)
  }

  function handleClearFilters() {
    handleFiltersChange({})
  }

  function handleRunSelect(run: RunSummary) {
    setSelectedRun(run)
    setRunDetails(null)
    setDetailsLoading(true)
    setDetailsError(null)
  }

  return (
    <div className="runs-page d-flex flex-column">
      <RunsFilters
        filters={filters}
        onFiltersChange={handleFiltersChange}
        onClear={handleClearFilters}
      />

      {loading && (
        <p className="text-secondary">Loading runs...</p>
      )}

      {error && (
        <div className="alert alert-danger">{error}</div>
      )}

      {!loading && !error && runs.length === 0 && (
        <div className="text-center py-5">
          <h5>No runs found</h5>
          <p className="text-secondary">
            Try changing or clearing your filters.
          </p>
        </div>
      )}

      {!loading && !error && runs.length > 0 && (
        <RunsTable
          runs={runs}
          onRunSelect={handleRunSelect}
        />
      )}

      {selectedRun && (
        <div className="card mt-3 p-3 run-details-panel">
          <h5>Run Details</h5>

          {detailsLoading && (
            <p className="text-secondary">Loading run details...</p>
          )}

          {detailsError && (
            <div className="alert alert-danger">{detailsError}</div>
          )}

          {runDetails && (
            <pre className="mb-0">
              {JSON.stringify(runDetails, null, 2)}
            </pre>
          )}
        </div>
      )}
    </div>
  )
}

export default RunsPage
