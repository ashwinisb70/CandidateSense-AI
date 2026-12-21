import type { LucideIcon } from 'lucide-react'

export interface Activity {
  title: string
  description: string
  time: string
  icon: LucideIcon
  iconClassName: string
}

interface RecentActivitiesProps {
  activities: Activity[]
}

export function RecentActivities({ activities }: RecentActivitiesProps) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="flex items-center justify-between gap-3 border-b border-slate-200 px-5 py-4">
        <h2 className="font-semibold text-slate-900">Recent Activities</h2>
        <span className="shrink-0 rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-700 ring-1 ring-inset ring-amber-200">
          Sample Data
        </span>
      </div>
      <div className="divide-y divide-slate-100 px-5">
        {activities.map((activity) => {
          const Icon = activity.icon
          return (
            <div key={`${activity.title}-${activity.time}`} className="flex gap-3 py-4">
              <div className={`mt-0.5 rounded-lg p-2 ${activity.iconClassName}`}>
                <Icon className="h-4 w-4" aria-hidden="true" />
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-slate-800">{activity.title}</p>
                <p className="mt-0.5 text-xs leading-5 text-slate-500">
                  {activity.description}
                </p>
              </div>
              <time className="shrink-0 text-xs text-slate-400">{activity.time}</time>
            </div>
          )
        })}
      </div>
    </section>
  )
}
