import type { LucideIcon } from 'lucide-react'

export interface QuickAction {
  label: string
  to: string
  icon: LucideIcon
}

interface QuickActionsProps {
  actions: QuickAction[]
  onNavigate: (to: string) => void
}

export function QuickActions({ actions, onNavigate }: QuickActionsProps) {
  return (
    <section>
      <h2 className="mb-3 text-base font-semibold text-slate-900">Quick Actions</h2>
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {actions.map((action) => {
          const Icon = action.icon
          return (
            <button
              type="button"
              key={action.label}
              onClick={() => onNavigate(action.to)}
              className="flex min-h-16 items-center gap-3 rounded-xl border border-slate-200 bg-white p-4 text-left text-sm font-medium text-slate-700 shadow-sm transition hover:border-indigo-200 hover:bg-indigo-50/60"
            >
              <div className="rounded-lg bg-indigo-50 p-2 text-indigo-600">
                <Icon className="h-4 w-4" aria-hidden="true" />
              </div>
              {action.label}
            </button>
          )
        })}
      </div>
    </section>
  )
}
