import {
  BarChart3,
  BriefcaseBusiness,
  ClipboardCheck,
  LayoutDashboard,
  Settings,
  UserRound,
  UserRoundCheck,
  FileText,
} from 'lucide-react'
import { NavLink } from 'react-router-dom'
import type { NavigationItem } from '../../types/navigation'

const navigationItems: NavigationItem[] = [
  { label: 'Dashboard', to: '/dashboard', icon: LayoutDashboard },
  { label: 'Candidates', to: '/candidates', icon: UserRound },
  { label: 'Resume Analysis', to: '/resume-analysis', icon: FileText },
  { label: 'Job Matching', to: '/job-matching', icon: BriefcaseBusiness },
  { label: 'Interview Questions', to: '/interview-questions', icon: ClipboardCheck },
  { label: 'Interview Evaluation', to: '/interview-evaluation', icon: UserRoundCheck },
  { label: 'Assessment Reports', to: '/assessment-reports', icon: BarChart3 },
  { label: 'Settings', to: '/settings', icon: Settings },
]

interface SidebarProps {
  onNavigate?: () => void
}

export function Sidebar({ onNavigate }: SidebarProps) {
  return (
    <aside className="flex h-full flex-col bg-slate-950 px-4 py-5 text-white">
      <div className="mb-8 px-2">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-500 text-sm font-bold">
            CS
          </div>
          <div>
            <p className="text-sm font-semibold">CandidateSense</p>
            <p className="text-xs text-slate-400">AI</p>
          </div>
        </div>
      </div>
      <nav className="space-y-1" aria-label="Primary navigation">
        {navigationItems.map((item) => {
          const Icon = item.icon
          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={onNavigate}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition ${
                  isActive
                    ? 'bg-indigo-500 text-white'
                    : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </NavLink>
          )
        })}
      </nav>
    </aside>
  )
}
