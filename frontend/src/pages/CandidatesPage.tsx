import { useCallback, useEffect, useState } from 'react'
import axios from 'axios'
import { AlertCircle, LoaderCircle, RefreshCw, UsersRound } from 'lucide-react'
import { PageHeader } from '../components/common/PageHeader'
import { getCandidates } from '../services/candidateService'
import type { Candidate } from '../types/candidate'

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    if (error.code === 'ECONNABORTED') {
      return 'The candidate request timed out. Please try again.'
    }
    if (!error.response) {
      return 'Unable to reach the backend. Check that it is running.'
    }
    if (typeof error.response.data === 'object' && error.response.data !== null) {
      const detail = (error.response.data as { detail?: unknown }).detail
      if (typeof detail === 'string') {
        return detail
      }
    }
    return `The backend returned HTTP ${error.response.status}.`
  }
  return 'An unexpected error occurred while loading candidates.'
}

function formatExperience(experience: number | undefined): string {
  if (experience === undefined) {
    return 'Not provided'
  }
  return `${experience} ${experience === 1 ? 'year' : 'years'}`
}

export function CandidatesPage() {
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadCandidates = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const records = await getCandidates()
      setCandidates(records)
    } catch (requestError) {
      setError(getErrorMessage(requestError))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true

    async function loadInitialCandidates() {
      try {
        const records = await getCandidates()
        if (active) {
          setCandidates(records)
        }
      } catch (requestError) {
        if (active) {
          setError(getErrorMessage(requestError))
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    void loadInitialCandidates()
    return () => {
      active = false
    }
  }, [])

  return (
    <div className="min-w-0">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <PageHeader
          title="Candidates"
          description="Candidate records returned by the connected backend."
        />
        <button
          type="button"
          onClick={() => void loadCandidates()}
          disabled={loading}
          className="mb-6 inline-flex items-center justify-center gap-2 self-start rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {loading && (
        <section className="rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
          <div className="flex items-center justify-center gap-3 text-sm text-slate-500">
            <LoaderCircle className="h-5 w-5 animate-spin text-indigo-600" />
            Loading candidates...
          </div>
        </section>
      )}

      {!loading && error && (
        <section className="rounded-xl border border-red-200 bg-red-50 p-5">
          <div className="flex items-start gap-3">
            <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-red-600" />
            <div>
              <h2 className="text-sm font-semibold text-red-900">
                Candidates could not be loaded
              </h2>
              <p className="mt-1 text-sm text-red-700">{error}</p>
            </div>
          </div>
        </section>
      )}

      {!loading && !error && candidates.length === 0 && (
        <section className="rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
          <div className="flex min-h-64 flex-col items-center justify-center text-center">
            <div className="mb-4 rounded-full bg-slate-100 p-3 text-slate-500">
              <UsersRound className="h-6 w-6" />
            </div>
            <h2 className="text-base font-semibold text-slate-900">
              No candidates found
            </h2>
            <p className="mt-1 max-w-md text-sm text-slate-500">
              The backend returned no candidate records.
            </p>
          </div>
        </section>
      )}

      {!loading && !error && candidates.length > 0 && (
        <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
          <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
            <h2 className="font-semibold text-slate-900">Candidate records</h2>
            <span className="text-sm text-slate-500">
              {candidates.length} {candidates.length === 1 ? 'candidate' : 'candidates'}
            </span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-5 py-3 font-medium">Candidate</th>
                  <th className="px-5 py-3 font-medium">Email</th>
                  <th className="px-5 py-3 font-medium">Job role</th>
                  <th className="px-5 py-3 text-right font-medium">Experience</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {candidates.map((candidate) => (
                  <tr key={candidate._id} className="hover:bg-slate-50/70">
                    <td className="px-5 py-4 font-medium text-slate-800">
                      {candidate.candidate_name ?? 'Not provided'}
                    </td>
                    <td className="px-5 py-4 text-slate-500">
                      {candidate.email ?? 'Not provided'}
                    </td>
                    <td className="px-5 py-4 text-slate-500">
                      {candidate.job_role ?? 'Not provided'}
                    </td>
                    <td className="px-5 py-4 text-right font-semibold text-slate-700">
                      {formatExperience(candidate.experience)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  )
}
