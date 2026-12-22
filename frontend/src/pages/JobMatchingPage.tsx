import {
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
  RefreshCw,
  RotateCcw,
  Sparkles,
  UsersRound,
} from 'lucide-react'
import axios from 'axios'
import { useEffect, useState } from 'react'
import { PageHeader } from '../components/common/PageHeader'
import { getCandidates } from '../services/candidateService'
import { extractJobDescriptionSkills } from '../services/jobDescriptionService'
import { matchCandidateJobDescription } from '../services/skillMatchService'
import type { Candidate } from '../types/candidate'
import type { JobDescriptionSkillsResponse } from '../types/jobDescription'
import type { SkillMatchResponse } from '../types/skillMatch'

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    if (error.code === 'ECONNABORTED') {
      return 'The request timed out. Please try again.'
    }
    if (!error.response) {
      return 'Unable to reach the backend. Check that it is running.'
    }
    const data = error.response.data as { detail?: unknown } | undefined
    if (typeof data?.detail === 'string') {
      return data.detail
    }
    return `The backend returned HTTP ${error.response.status}.`
  }
  return 'An unexpected error occurred.'
}

function SkillBadges({
  skills,
  emptyText,
}: {
  skills: string[]
  emptyText: string
}) {
  if (skills.length === 0) {
    return <p className="text-sm text-slate-500">{emptyText}</p>
  }
  return (
    <div className="flex flex-wrap gap-2">
      {skills.map((skill) => (
        <span
          key={skill}
          className="rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-sm font-medium text-indigo-700"
        >
          {skill}
        </span>
      ))}
    </div>
  )
}

export function JobMatchingPage() {
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [candidateLoading, setCandidateLoading] = useState(true)
  const [candidateError, setCandidateError] = useState('')
  const [selectedCandidateId, setSelectedCandidateId] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [validationError, setValidationError] = useState('')
  const [apiError, setApiError] = useState('')
  const [extracting, setExtracting] = useState(false)
  const [matching, setMatching] = useState(false)
  const [extractionResult, setExtractionResult] =
    useState<JobDescriptionSkillsResponse | null>(null)
  const [matchResult, setMatchResult] =
    useState<SkillMatchResponse | null>(null)

  useEffect(() => {
    let active = true
    async function loadCandidates() {
      try {
        const records = await getCandidates()
        if (active) setCandidates(records)
      } catch (error) {
        if (active) setCandidateError(getErrorMessage(error))
      } finally {
        if (active) setCandidateLoading(false)
      }
    }
    void loadCandidates()
    return () => {
      active = false
    }
  }, [])

  const selectedCandidate = candidates.find(
    (candidate) => candidate._id === selectedCandidateId,
  )
  const resumeSkillsExtracted =
    selectedCandidate !== undefined &&
    Object.prototype.hasOwnProperty.call(selectedCandidate, 'extracted_skills') &&
    Array.isArray(selectedCandidate.extracted_skills)

  async function handleExtract() {
    if (!jobDescription.trim()) {
      setValidationError('Enter a job description before extracting skills.')
      setApiError('')
      setExtractionResult(null)
      return
    }
    setValidationError('')
    setApiError('')
    setExtractionResult(null)
    setExtracting(true)
    try {
      setExtractionResult(await extractJobDescriptionSkills(jobDescription))
    } catch (error) {
      setApiError(getErrorMessage(error))
    } finally {
      setExtracting(false)
    }
  }

  async function handleMatch() {
    if (!selectedCandidateId) {
      setValidationError('Select a candidate before matching skills.')
      setApiError('')
      setMatchResult(null)
      return
    }
    if (!resumeSkillsExtracted) {
      setValidationError(
        'Resume skills must be extracted for this candidate before matching.',
      )
      setApiError('')
      setMatchResult(null)
      return
    }
    if (!jobDescription.trim()) {
      setValidationError('Enter a job description before matching skills.')
      setApiError('')
      setMatchResult(null)
      return
    }
    setValidationError('')
    setApiError('')
    setMatchResult(null)
    setMatching(true)
    try {
      setMatchResult(
        await matchCandidateJobDescription(
          selectedCandidateId,
          jobDescription,
        ),
      )
    } catch (error) {
      setApiError(getErrorMessage(error))
    } finally {
      setMatching(false)
    }
  }

  function handleClear() {
    setSelectedCandidateId('')
    setJobDescription('')
    setValidationError('')
    setApiError('')
    setExtractionResult(null)
    setMatchResult(null)
  }

  function resetCandidateSpecificResults() {
    setMatchResult(null)
    setApiError('')
  }

  return (
    <div className="min-w-0">
      <PageHeader
        title="Job Matching"
        description="Extract job skills and compare them with a candidate resume."
      />

      <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
          <div className="mb-5">
            <label htmlFor="match-candidate" className="mb-2 block text-sm font-medium text-slate-700">
              Candidate
            </label>
            {candidateLoading ? (
              <div className="flex h-10 items-center gap-2 text-sm text-slate-500">
                <LoaderCircle className="h-4 w-4 animate-spin" />
                Loading candidates...
              </div>
            ) : (
              <select
                id="match-candidate"
                value={selectedCandidateId}
                onChange={(event) => {
                  setSelectedCandidateId(event.target.value)
                  resetCandidateSpecificResults()
                }}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-800 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              >
                <option value="">Select a candidate</option>
                {candidates.map((candidate) => (
                  <option key={candidate._id} value={candidate._id}>
                    {candidate.candidate_name ?? 'Unnamed candidate'}
                    {candidate.job_role ? ` — ${candidate.job_role}` : ''}
                  </option>
                ))}
              </select>
            )}
            {candidateError && <p className="mt-2 text-sm text-red-600">{candidateError}</p>}
            {selectedCandidateId && !resumeSkillsExtracted && (
              <p className="mt-2 text-sm text-amber-700">
                Resume skills must be extracted for this candidate before matching.
              </p>
            )}
          </div>

          <label htmlFor="job-description" className="mb-2 block text-sm font-medium text-slate-700">
            Job description
          </label>
          <textarea
            id="job-description"
            value={jobDescription}
            onChange={(event) => {
              setJobDescription(event.target.value)
              setMatchResult(null)
              setValidationError('')
            }}
            rows={12}
            placeholder="Paste the job description here..."
            className="w-full resize-y rounded-lg border border-slate-300 px-4 py-3 text-sm leading-6 text-slate-800 outline-none placeholder:text-slate-400 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
          />

          {(validationError || apiError) && (
            <div role="alert" className="mt-4 flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              {validationError || apiError}
            </div>
          )}

          <div className="mt-5 flex flex-col gap-3 sm:flex-row">
            <button type="button" onClick={() => void handleExtract()} disabled={extracting || matching} className="inline-flex items-center justify-center gap-2 rounded-lg border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-sm font-medium text-indigo-700 hover:bg-indigo-100 disabled:cursor-not-allowed disabled:opacity-50">
              {extracting ? <LoaderCircle className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
              {extracting ? 'Extracting...' : 'Extract Skills'}
            </button>
            <button type="button" onClick={() => void handleMatch()} disabled={extracting || matching} className="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50">
              {matching ? <LoaderCircle className="h-4 w-4 animate-spin" /> : apiError ? <RefreshCw className="h-4 w-4" /> : <UsersRound className="h-4 w-4" />}
              {matching ? 'Matching...' : apiError ? 'Retry Match' : 'Match Skills'}
            </button>
            <button type="button" onClick={handleClear} disabled={extracting || matching} className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50">
              <RotateCcw className="h-4 w-4" />
              Clear
            </button>
          </div>

          {extractionResult && (
            <div className="mt-6 border-t border-slate-200 pt-6">
              <div className="mb-3 flex items-center justify-between">
                <h2 className="text-sm font-semibold text-slate-800">Extracted job skills</h2>
                <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                  {extractionResult.skills_count} {extractionResult.skills_count === 1 ? 'skill' : 'skills'}
                </span>
              </div>
              {extractionResult.extracted_skills.length === 0 ? (
                <p className="text-sm text-slate-500">No technical skills were extracted.</p>
              ) : (
                <SkillBadges skills={extractionResult.extracted_skills} emptyText="" />
              )}
            </div>
          )}

          {matchResult && matchResult.candidate_id === selectedCandidateId && (
            <div className="mt-6 border-t border-slate-200 pt-6">
              <div className="mb-5 flex flex-col gap-4 rounded-xl bg-indigo-600 p-5 text-white sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <p className="text-sm font-medium text-indigo-100">Match percentage</p>
                  <p className="mt-1 text-4xl font-semibold">{matchResult.match_percentage}%</p>
                </div>
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="rounded-lg bg-white/10 px-3 py-2"><p className="text-lg font-semibold">{matchResult.total_required_skills}</p><p className="text-xs text-indigo-100">Required</p></div>
                  <div className="rounded-lg bg-white/10 px-3 py-2"><p className="text-lg font-semibold">{matchResult.matched_skills_count}</p><p className="text-xs text-indigo-100">Matched</p></div>
                  <div className="rounded-lg bg-white/10 px-3 py-2"><p className="text-lg font-semibold">{matchResult.missing_skills_count}</p><p className="text-xs text-indigo-100">Missing</p></div>
                </div>
              </div>

              {[
                ['Matched Skills', matchResult.matched_skills, 'No matched skills.'],
                ['Missing Skills', matchResult.missing_skills, 'No missing skills.'],
                ['Additional Skills', matchResult.additional_skills, 'No additional resume skills.'],
              ].map(([title, skills, emptyText]) => (
                <div key={title as string} className="mb-5 last:mb-0">
                  <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-800">
                    <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                    {title as string}
                  </h3>
                  <SkillBadges skills={skills as string[]} emptyText={emptyText as string} />
                </div>
              ))}
            </div>
          )}
        </section>

        <aside className="h-fit rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center gap-2 text-slate-800">
            <UsersRound className="h-5 w-5 text-indigo-600" />
            <h2 className="font-semibold">Matching guide</h2>
          </div>
          <p className="text-sm leading-6 text-slate-500">
            Select a candidate with extracted resume skills, then paste a job description and run Match Skills.
          </p>
        </aside>
      </div>
    </div>
  )
}
