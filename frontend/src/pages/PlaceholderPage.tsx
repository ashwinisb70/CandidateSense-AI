import { Inbox } from 'lucide-react'

interface PlaceholderPageProps {
  title: string
  description: string
  emptyTitle: string
  emptyDescription: string
}

export function PlaceholderPage({
  title,
  description,
  emptyTitle,
  emptyDescription,
}: PlaceholderPageProps) {
  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
        <p className="mt-1 max-w-2xl text-sm text-slate-500">{description}</p>
      </div>
      <section className="rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="flex min-h-64 flex-col items-center justify-center text-center">
          <div className="mb-4 rounded-full bg-slate-100 p-3 text-slate-500">
            <Inbox className="h-6 w-6" />
          </div>
          <h2 className="text-base font-semibold text-slate-900">{emptyTitle}</h2>
          <p className="mt-1 max-w-md text-sm text-slate-500">{emptyDescription}</p>
        </div>
      </section>
    </div>
  )
}
