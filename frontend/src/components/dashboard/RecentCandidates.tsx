import { StatusBadge, type CandidateStatus } from '../common/StatusBadge'

interface Candidate {
  name: string
  role: string
  status: CandidateStatus
  score: string
}

interface RecentCandidatesProps {
  candidates: Candidate[]
}

export function RecentCandidates({ candidates }: RecentCandidatesProps) {
  return (
    <section className="min-w-0 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="flex items-center justify-between gap-3 border-b border-slate-200 px-5 py-4">
        <h2 className="font-semibold text-slate-900">Recent Candidates</h2>
        <span className="shrink-0 rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-700 ring-1 ring-inset ring-amber-200">
          Sample Data
        </span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[620px] text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-5 py-3 font-medium">Candidate</th>
              <th className="px-5 py-3 font-medium">Job role</th>
              <th className="px-5 py-3 font-medium">Application status</th>
              <th className="px-5 py-3 text-right font-medium">Match score</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {candidates.map((candidate) => (
              <tr key={candidate.name} className="hover:bg-slate-50/70">
                <td className="px-5 py-4 font-medium text-slate-800">
                  {candidate.name}
                </td>
                <td className="px-5 py-4 text-slate-500">{candidate.role}</td>
                <td className="px-5 py-4">
                  <StatusBadge status={candidate.status} />
                </td>
                <td className="px-5 py-4 text-right font-semibold text-slate-700">
                  {candidate.score}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
