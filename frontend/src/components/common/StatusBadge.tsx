export type CandidateStatus =
  | 'In review'
  | 'Shortlisted'
  | 'Interview'
  | 'Rejected'

interface StatusBadgeProps {
  status: CandidateStatus
}

const statusStyles: Record<CandidateStatus, string> = {
  'In review': 'bg-amber-50 text-amber-700 ring-amber-200',
  Shortlisted: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  Interview: 'bg-indigo-50 text-indigo-700 ring-indigo-200',
  Rejected: 'bg-slate-100 text-slate-600 ring-slate-200',
}

export function StatusBadge({ status }: StatusBadgeProps) {
  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ring-inset ${statusStyles[status]}`}
    >
      {status}
    </span>
  )
}
