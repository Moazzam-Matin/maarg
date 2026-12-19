
import type { ReactNode } from 'react'

import Sidebar from './Sidebar'
import TopBar from './TopBar'

interface DashboardLayoutProps {
  currentPage: string
  pageTitle: string
  backendStatus: 'healthy' | 'unhealthy' | 'checking'
  onNavigate: (page: string) => void
  children: ReactNode
}

function DashboardLayout({
  currentPage,
  pageTitle,
  backendStatus,
  onNavigate,
  children,
}: DashboardLayoutProps) {
  return (
    <div className="dashboard-layout d-flex">
      <Sidebar
        currentPage={currentPage}
        onNavigate={onNavigate}
      />

      <div className="dashboard-content flex-grow-1 d-flex flex-column">
        <TopBar
          title={pageTitle}
          backendStatus={backendStatus}
        />

        <main className="dashboard-main flex-grow-1 p-4 bg-body-tertiary">
          {children}
        </main>
      </div>
    </div>
  )
}

export default DashboardLayout
