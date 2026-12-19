interface SidebarProps {
  currentPage: string
  onNavigate: (page: string) => void
}

const navigationItems = [
  { id: 'overview', label: 'Overview', icon: '▦' },
  { id: 'runs', label: 'Runs', icon: '▤' },
  { id: 'experiments', label: 'Experiments', icon: '◫' },
]

function Sidebar({ currentPage, onNavigate }: SidebarProps) {
  return (
    <aside className="sidebar border-end bg-light">
      <div className="px-4 py-4 border-bottom">
        <h4 className="fw-bold mb-1">maarg</h4>
        <small className="text-secondary">
          Execution Tracking
        </small>
      </div>

      <nav className="p-3">
        <small className="text-uppercase text-secondary fw-semibold px-2">
          Workspace
        </small>

        <div className="mt-3">
          {navigationItems.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`btn w-100 text-start mb-1 ${
                currentPage === item.id
                  ? 'btn-primary'
                  : 'btn-light'
              }`}
              onClick={() => onNavigate(item.id)}
            >
              <span className="me-3">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </div>
      </nav>
    </aside>
  )
}

export default Sidebar