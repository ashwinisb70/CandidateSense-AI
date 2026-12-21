import { useState } from 'react'
import { Menu, X } from 'lucide-react'
import { Outlet, useLocation } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { Topbar } from './Topbar'

const pageTitles: Record<string, string> = {
  '/dashboard': 'Dashboard',
  '/candidates': 'Candidates',
  '/resume-analysis': 'Resume Analysis',
  '/job-matching': 'Job Matching',
  '/interview-questions': 'Interview Questions',
  '/interview-evaluation': 'Interview Evaluation',
  '/assessment-reports': 'Assessment Reports',
  '/settings': 'Settings',
}

export function AppLayout() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const location = useLocation()
  const pageTitle = pageTitles[location.pathname] ?? 'Dashboard'

  return (
    <div className="min-h-screen bg-slate-50">
      <div className="fixed inset-y-0 left-0 z-40 hidden w-64 lg:block">
        <Sidebar />
      </div>

      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <button
            type="button"
            aria-label="Close navigation"
            className="absolute inset-0 bg-slate-950/50"
            onClick={() => setMobileMenuOpen(false)}
          />
          <div className="relative h-full w-64">
            <button
              type="button"
              aria-label="Close navigation"
              className="absolute right-3 top-3 z-10 rounded-lg p-2 text-slate-300 hover:bg-white/10"
              onClick={() => setMobileMenuOpen(false)}
            >
              <X className="h-5 w-5" />
            </button>
            <Sidebar onNavigate={() => setMobileMenuOpen(false)} />
          </div>
        </div>
      )}

      <div className="lg:pl-64">
        <Topbar pageTitle={pageTitle} />
        <main className="p-4 sm:p-6 lg:p-8">
          <div className="mb-6 flex items-center gap-3 lg:hidden">
            <button
              type="button"
              aria-label="Open navigation"
              className="rounded-lg border border-slate-200 bg-white p-2 text-slate-700 shadow-sm"
              onClick={() => setMobileMenuOpen(true)}
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="text-sm font-semibold text-slate-800">
              {pageTitle}
            </span>
          </div>
          <Outlet />
        </main>
      </div>
    </div>
  )
}
