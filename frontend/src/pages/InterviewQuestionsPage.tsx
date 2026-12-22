import {
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
  RotateCcw,
  Sparkles,
  UsersRound,
} from 'lucide-react'
import axios from 'axios'
import { useEffect, useState } from 'react'
import { PageHeader } from '../components/common/PageHeader'
import { getCandidates } from '../services/candidateService'
import { generateInterviewQuestions } from '../services/interviewQuestionsService'
import type { Candidate } from '../types/candidate'
import type { InterviewQuestionResponse } from '../types/interviewQuestions'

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

function DifficultyBadge({ difficulty }: { difficulty: string }) {
  const styles =
    difficulty === 'Beginner'
      ? 'bg-emerald-50 text-emerald-700 ring-emerald-200'
      : difficulty === 'Intermediate'
        ? 'bg-amber-50 text-amber-700 ring-amber-200'
        : 'bg-red-50 text-red-700 ring-red-200'

  return (
    <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ring-inset ${styles}`}>
      {difficulty}
    </span>
  )
}

export function InterviewQuestionsPage() {
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [candidateLoading, setCandidateLoading] = useState(true)
  const [candidateError, setCandidateError] = useState('')
  const [selectedCandidateId, setSelectedCandidateId] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [numberOfQuestions, setNumberOfQuestions] = useState(10)
  const [validationError, setValidationError] = useState('')
  const [apiError, setApiError] = useState('')
  const [generating, setGenerating] = useState(false)
  const [result, setResult] =
    useState<InterviewQuestionResponse | null>(null)

  useEffect(() => {
    let active = true

    async function loadCandidates() {
      try {
        const records = await getCandidates()
        if (active) {
          setCandidates(records)
        }
      } catch (error) {
        if (active) {
          setCandidateError(getErrorMessage(error))
        }
      } finally {
        if (active) {
          setCandidateLoading(false)
        }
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
  const hasExtractedResumeSkills =
    Array.isArray(selectedCandidate?.extracted_skills) &&
    selectedCandidate.extracted_skills.length > 0

  async function handleGenerate() {
    if (generating) {
      return
    }
    if (!selectedCandidateId) {
      setValidationError('Select a candidate before generating questions.')
      setApiError('')
      setResult(null)
      return
    }
    if (!hasExtractedResumeSkills) {
      setValidationError(
        'Resume skills must be extracted for this candidate before generating questions.',
      )
      setApiError('')
      setResult(null)
      return
    }
    if (!jobDescription.trim()) {
      setValidationError('Enter a job description before generating questions.')
      setApiError('')
      setResult(null)
      return
    }
    if (
      !Number.isInteger(numberOfQuestions) ||
      numberOfQuestions < 1 ||
      numberOfQuestions > 20
    ) {
      setValidationError('Question count must be between 1 and 20.')
      setApiError('')
      setResult(null)
      return
    }

    setValidationError('')
    setApiError('')
    setResult(null)
    setGenerating(true)
    try {
      const response = await generateInterviewQuestions(selectedCandidateId, {
        job_description: jobDescription,
        number_of_questions: numberOfQuestions,
      })
      setResult(response)
    } catch (error) {
      setApiError(getErrorMessage(error))
    } finally {
      setGenerating(false)
    }
  }

  function handleClear() {
    setSelectedCandidateId('')
    setJobDescription('')
    setNumberOfQuestions(10)
    setValidationError('')
    setApiError('')
    setResult(null)
  }

  return (
    <div className="min-w-0">
      <PageHeader
        title="Interview Questions"
        description="Generate technical interview questions from a candidate and job description."
      />

      <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
          <div className="mb-5">
            <label htmlFor="interview-candidate" className="mb-2 block text-sm font-medium text-slate-700">
              Candidate
            </label>
            {candidateLoading ? (
              <div className="flex h-10 items-center gap-2 text-sm text-slate-500">
                <LoaderCircle className="h-4 w-4 animate-spin" />
                Loading candidates...
              </div>
            ) : (
              <select
                id="interview-candidate"
                value={selectedCandidateId}
                onChange={(event) => {
                  setSelectedCandidateId(event.target.value)
                  setResult(null)
                  setApiError('')
                  setValidationError('')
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
            {candidateError && (
              <p className="mt-2 text-sm text-red-600">{candidateError}</p>
            )}
            {selectedCandidateId && !hasExtractedResumeSkills && (
              <p className="mt-2 text-sm text-amber-700">
                Resume skills must be extracted for this candidate before generating questions.
              </p>
            )}
          </div>

          <div className="mb-5">
            <label htmlFor="interview-job-description" className="mb-2 block text-sm font-medium text-slate-700">
              Job description <span className="text-red-600">*</span>
            </label>
            <textarea
              id="interview-job-description"
              required
              value={jobDescription}
              onChange={(event) => {
                setJobDescription(event.target.value)
                setResult(null)
                setValidationError('')
              }}
              rows={10}
              placeholder="Paste the job description here..."
              className="w-full resize-y rounded-lg border border-slate-300 px-4 py-3 text-sm leading-6 text-slate-800 outline-none placeholder:text-slate-400 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          <div className="mb-5 max-w-xs">
            <label htmlFor="interview-question-count" className="mb-2 block text-sm font-medium text-slate-700">
              Number of questions
            </label>
            <input
              id="interview-question-count"
              type="number"
              min={1}
              max={20}
              value={numberOfQuestions}
              onChange={(event) => setNumberOfQuestions(event.target.valueAsNumber)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm text-slate-800 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          {(validationError || apiError) && (
            <div role="alert" className="mt-4 flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              {validationError || apiError}
            </div>
          )}

          <div className="mt-5 flex flex-col gap-3 sm:flex-row">
            <button
              type="button"
              onClick={() => void handleGenerate()}
              disabled={generating}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {generating ? (
                <LoaderCircle className="h-4 w-4 animate-spin" />
              ) : (
                <Sparkles className="h-4 w-4" />
              )}
              {generating ? 'Generating...' : apiError ? 'Retry generation' : 'Generate Questions'}
            </button>
            <button
              type="button"
              onClick={handleClear}
              disabled={generating}
              className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <RotateCcw className="h-4 w-4" />
              Clear
            </button>
          </div>

          {result && (
            <div className="mt-6 border-t border-slate-200 pt-6">
              {result.questions.length === 0 ? (
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
                  No interview questions were generated.
                </div>
              ) : (
                <>
                  <div className="mb-5 grid gap-3 sm:grid-cols-3">
                    <div className="rounded-lg border border-slate-200 p-4">
                      <p className="text-xs font-medium uppercase tracking-wide text-slate-400">Candidate</p>
                      <p className="mt-2 font-semibold text-slate-800">{result.candidate_name || 'Not provided'}</p>
                    </div>
                    <div className="rounded-lg border border-slate-200 p-4">
                      <p className="text-xs font-medium uppercase tracking-wide text-slate-400">Total questions</p>
                      <p className="mt-2 font-semibold text-slate-800">{result.total_questions}</p>
                    </div>
                    <div className="rounded-lg border border-slate-200 p-4">
                      <p className="text-xs font-medium uppercase tracking-wide text-slate-400">Skills covered</p>
                      <p className="mt-2 font-semibold text-slate-800">{result.skills_covered.length}</p>
                    </div>
                  </div>

                  {result.skills_covered.length > 0 && (
                    <div className="mb-5">
                      <h2 className="mb-3 text-sm font-semibold text-slate-800">Skills covered</h2>
                      <div className="flex flex-wrap gap-2">
                        {result.skills_covered.map((skill) => (
                          <span key={skill} className="rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-sm font-medium text-indigo-700">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  <div className="space-y-3">
                    {result.questions.map((item, index) => (
                      <article key={item.question_id} className="rounded-xl border border-slate-200 p-4 sm:p-5">
                        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <span className="flex h-7 w-7 items-center justify-center rounded-full bg-slate-100 text-xs font-semibold text-slate-700">
                              {index + 1}
                            </span>
                            <span className="text-sm font-semibold text-slate-800">{item.skill}</span>
                          </div>
                          <DifficultyBadge difficulty={item.difficulty} />
                        </div>
                        <p className="text-sm leading-6 text-slate-700">{item.question}</p>
                      </article>
                    ))}
                  </div>
                </>
              )}
            </div>
          )}
        </section>

        <aside className="h-fit rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center gap-2 text-slate-800">
            <UsersRound className="h-5 w-5 text-indigo-600" />
            <h2 className="font-semibold">Generation guide</h2>
          </div>
          <p className="text-sm leading-6 text-slate-500">
            Select a candidate with extracted resume skills, enter a job description, and choose between 1 and 20 questions.
          </p>
          <div className="mt-4 flex items-start gap-2 rounded-lg bg-slate-50 p-3 text-sm text-slate-600">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
            Questions are generated using the backend skill catalog.
          </div>
        </aside>
      </div>
    </div>
  )
}
