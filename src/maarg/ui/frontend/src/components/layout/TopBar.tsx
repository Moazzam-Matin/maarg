interface TopBarProps {
  title: string
  backendStatus: 'healthy' | 'unhealthy' | 'checking'
}

function TopBar({ title, backendStatus }: TopBarProps) {
  const statusLabels = {
    healthy: 'Backend connected',
    unhealthy: 'Backend unavailable',
    checking: 'Checking backend...',
  }

  const statusColors = {
    healthy: 'bg-success',
    unhealthy: 'bg-danger',
    checking: 'bg-secondary',
  }

  return (
    <header className="topbar border-bottom bg-white px-4 py-3 d-flex justify-content-between align-items-center">
      <h5 className="mb-0">{title}</h5>

      <div className="d-flex align-items-center gap-2">
        <span
          className={`rounded-circle ${statusColors[backendStatus]}`}
          style={{ width: '9px', height: '9px' }}
        />
        <small className="text-secondary">
          {statusLabels[backendStatus]}
        </small>
      </div>
    </header>
  )
}

export default TopBar