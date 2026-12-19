import type { RunSummary } from '../../../types/run'

interface RunsTableProps {
  runs: RunSummary[]
  onRunSelect: (run: RunSummary) => void
}

function formatStatus(status: string): string {
  return status
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

function getStatusClass(status: string): string {
  switch (status) {
    case 'completed':
    case 'success':
      return 'text-bg-success'

    case 'closed_early':
      return 'text-bg-warning'

    case 'failed':
      return 'text-bg-danger'

    default:
      return 'text-bg-secondary'
  }
}

function RunsTable({ runs, onRunSelect }: RunsTableProps) {
  return (
    <div className="table-responsive runs-table-container">
        <table className="table table-hover align-middle mb-0">
            <thead className="runs-table-header">
            <tr>
                <th>Run ID</th>
                <th>Function</th>
                <th>Experiment</th>
                <th>Tags</th>
                <th>Status</th>
                <th>Duration</th>
                <th>Timestamp</th>
            </tr>
        </thead>

        <tbody>
          {runs.map((run) => (
            <tr
              key={run.run_id}
              onClick={() => onRunSelect(run)}
              role="button"
              style={{ cursor: 'pointer' }}
            >
              <td>
                <code title={run.run_id}>
                  {run.run_id.slice(0, 8)}
                </code>
              </td>

              <td>{run.function}</td>
              <td>{run.experiment}</td>
              <td>
                <div className="d-flex flex-wrap gap-1">
                  {run.tags.length > 0 ? (
                      run.tags.map((tag) => (
                        <span key={tag} className="badge text-bg-light border">
                          {tag}
                        </span>
                    ))
                  ) : (
                    <span className="text-secondary">—</span>
                  )}
                </div>
              </td>

              <td>
                <span className={`badge ${getStatusClass(run.status)}`}>
                {formatStatus(run.status)}
                </span>
              </td>

              <td>{run.duration_sec.toFixed(3)} s</td>

              <td>
                {new Date(run.timestamp).toLocaleString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default RunsTable