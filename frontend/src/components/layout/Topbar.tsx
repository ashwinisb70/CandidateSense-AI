import { Bell, ChevronDown } from 'lucide-react'
import { BackendStatus } from '../common/BackendStatus'

interface TopbarProps {
  pageTitle: string
}

export function Topbar({ pageTitle }: TopbarProps) {
  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-200 bg-white px-4 sm:px-6 lg:px-8">
      <div className="hidden lg:block">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
          CandidateSense AI
        </p>
        <h1 className="text-lg font-semibold text-slate-900">{pageTitle}</h1>
      </div>
      <div className="ml-auto flex items-center gap-3">
        <BackendStatus />
        <button
          type="button"
          aria-label="Notifications"
          className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
        >
          <Bell className="h-5 w-5" />
        </button>
        <button
          type="button"
          className="flex items-center gap-2 rounded-lg border border-slate-200 px-2 py-1.5"
        >
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-indigo-100 text-xs font-semibold text-indigo-700">
            UA
          </div>
          <div className="hidden text-left sm:block">
            <p className="text-xs font-semibold text-slate-800">User Account</p>
            <p className="text-xs text-slate-500">Recruiter</p>
          </div>
          <ChevronDown className="h-4 w-4 text-slate-400" />
        </button>
      </div>
    </header>
  )
}
