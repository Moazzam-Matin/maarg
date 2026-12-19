import { useEffect, useState } from 'react'

import DashboardLayout from './components/layout/DashboardLayout'
import { getHealth } from './services/api'
import RunsPage from './features/runs/RunsPage'

type Page = 'overview' | 'runs' | 'experiments'
type BackendStatus = 'healthy' | 'unhealthy' | 'checking'

const pageTitles: Record<Page, string> = {
  overview: 'Overview',
  runs: 'Runs',
  experiments: 'Experiments',
}

function App() {
  const [currentPage, setCurrentPage] = useState<Page>('overview')
  const [backendStatus, setBackendStatus] =
    useState<BackendStatus>('checking')

  useEffect(() => {
    let isActive = true

    getHealth()
      .then((health) => {
        if (isActive) {
          setBackendStatus(
            health.status === 'healthy' ? 'healthy' : 'unhealthy',
          )
        }
      })
      .catch(() => {
        if (isActive) {
          setBackendStatus('unhealthy')
        }
      })

    return () => {
      isActive = false
    }
  }, [])

  return (
    <DashboardLayout
      currentPage={currentPage}
      pageTitle={pageTitles[currentPage]}
      backendStatus={backendStatus}
      onNavigate={(page) => setCurrentPage(page as Page)}
    >
      {currentPage === 'overview' && (
        <>
          <h4>Overview</h4>
          <p className="text-secondary">
            Your execution tracking overview will appear here.
          </p>
        </>
      )}

      {currentPage === 'runs' && <RunsPage />}

      {currentPage === 'experiments' && (
        <>
          <h4>Experiments</h4>
          <p className="text-secondary">
            Your experiments will appear here.
          </p>
        </>
      )}
    </DashboardLayout>
  )
}

export default App