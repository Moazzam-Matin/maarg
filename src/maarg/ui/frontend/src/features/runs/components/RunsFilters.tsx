
import type { RunFilters } from '../../../types/run'

interface RunsFiltersProps {
  filters: RunFilters
  onFiltersChange: (filters: RunFilters) => void
  onClear: () => void
}

function RunsFilters({
  filters,
  onFiltersChange,
  onClear,
}: RunsFiltersProps) {
  return (
    <div className="card mb-3">
      <div className="card-body">
        <div className="row g-3 align-items-end">
          <div className="col-md-3">
            <label htmlFor="filter-function" className="form-label">
              Function
            </label>
            <input
              id="filter-function"
              type="text"
              className="form-control"
              placeholder="Filter by function"
              value={filters.function ?? ''}
              onChange={(event) =>
                onFiltersChange({
                  ...filters,
                  function: event.target.value || undefined,
                })
              }
            />
          </div>

          <div className="col-md-3">
            <label htmlFor="filter-experiment" className="form-label">
              Experiment
            </label>
            <input
              id="filter-experiment"
              type="text"
              className="form-control"
              placeholder="Filter by experiment"
              value={filters.experiment ?? ''}
              onChange={(event) =>
                onFiltersChange({
                  ...filters,
                  experiment: event.target.value || undefined,
                })
              }
            />
          </div>

          <div className="col-md-2">
            <label htmlFor="filter-status" className="form-label">
              Status
            </label>
            <select
              id="filter-status"
              className="form-select"
              value={filters.status ?? ''}
              onChange={(event) =>
                onFiltersChange({
                  ...filters,
                  status: event.target.value
                    ? (event.target.value as RunFilters['status'])
                    : undefined,
                })
              }
            >
              <option value="">All</option>
              <option value="completed">Completed</option>
              <option value="closed_early">Closed Early</option>
              <option value="failed">Failed</option>
            </select>
          </div>

          <div className="col-md-2">
            <label htmlFor="filter-tags" className="form-label">
              Tags
            </label>
            <input
              id="filter-tags"
              type="text"
              className="form-control"
              placeholder="Enter a tag"
              value={filters.tags?.join(', ') ?? ''}
              onChange={(event) => {
                const tags = event.target.value
                  .split(',')
                  .map((tag) => tag.trim())
                  .filter(Boolean)

                onFiltersChange({
                  ...filters,
                  tags: tags.length > 0 ? tags : undefined,
                })
              }}
            />
          </div>

          <div className="col-md-2">
            <button
              type="button"
              className="btn btn-outline-secondary w-100"
              onClick={onClear}
            >
              Clear filters
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default RunsFilters
