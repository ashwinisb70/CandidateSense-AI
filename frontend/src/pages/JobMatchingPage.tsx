import {
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
  RefreshCw,
  RotateCcw,
  Sparkles,
} from 'lucide-react'
import axios from 'axios'
import { useState } from 'react'
import { PageHeader } from '../components/common/PageHeader'
import { extractJobDescriptionSkills } from '../services/jobDescriptionService'
import type { JobDescriptionSkillsResponse } from '../types/jobDescription'

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    if (error.code === 'ECONNABORTED') {
      return 'The skill extraction request timed out. Please try again.'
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

export function JobMatchingPage() {
  const [jobDescription, setJobDescription] = useState('')
  const [validationError, setValidationError] = useState('')
  const [apiError, setApiError] = useState('')
  const [extracting, setExtracting] = useState(false)
  const [result, setResult] =
    useState<JobDescriptionSkillsResponse | null>(null)

  async function handleExtract() {
    if (!jobDescription.trim()) {
      setValidationError(
        'Enter a job description before extracting skills.',
      )
      setApiError('')
      setResult(null)
      return
    }

    setValidationError('')
    setApiError('')
    setResult(null)
    setExtracting(true)
    try {
      const response = await extractJobDescriptionSkills(jobDescription)
      setResult(response)
    } catch (error) {
      setApiError(getErrorMessage(error))
    } finally {
      setExtracting(false)
    }
  }

  function handleClear() {
    setJobDescription('')
    setValidationError('')
    setApiError('')
    setResult(null)
  }

  return (
    <div className="min-w-0">
      <PageHeader
        title="Job Matching"
        description="Extract technical skills from a job description."
      />

      <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
          <div>
            <label
              htmlFor="job-description"
              className="mb-2 block text-sm font-medium text-slate-700"
            >
              Job description
            </label>
            <textarea
              id="job-description"
              value={jobDescription}
              onChange={(event) => {
                setJobDescription(event.target.value)
                if (validationError) {
                  setValidationError('')
                }
              }}
              rows={14}
              placeholder="Paste the job description here..."
              className="w-full resize-y rounded-lg border border-slate-300 px-4 py-3 text-sm leading-6 text-slate-800 outline-none placeholder:text-slate-400 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          {(validationError || apiError) && (
            <div
              role="alert"
              className="mt-4 flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              {validationError || apiError}
            </div>
          )}

          <div className="mt-5 flex flex-col gap-3 sm:flex-row">
            <button
              type="button"
              onClick={() => void handleExtract()}
              disabled={extracting}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {extracting ? (
                <LoaderCircle className="h-4 w-4 animate-spin" />
              ) : apiError ? (
                <RefreshCw className="h-4 w-4" />
              ) : (
                <Sparkles className="h-4 w-4" />
              )}
              {extracting
                ? 'Extracting...'
                : apiError
                  ? 'Retry extraction'
                  : 'Extract Skills'}
            </button>
            <button
              type="button"
              onClick={handleClear}
              disabled={extracting}
              className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <RotateCcw className="h-4 w-4" />
              Clear
            </button>
          </div>

          {result && (
            <div className="mt-6 border-t border-slate-200 pt-6">
              {result.extracted_skills.length === 0 ? (
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <div className="flex items-center justify-between gap-3">
                    <div className="flex items-start gap-2 text-sm text-slate-600">
                      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-slate-500" />
                      <span>No technical skills were extracted from this job description.</span>
                    </div>
                    <span className="shrink-0 rounded-full bg-slate-200 px-3 py-1 text-xs font-semibold text-slate-700">
                      0 skills
                    </span>
                  </div>
                </div>
              ) : (
                <>
                  <div className="mb-3 flex items-center justify-between gap-3">
                    <h2 className="text-sm font-semibold text-slate-800">
                      Extracted skills
                    </h2>
                    <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                      {result.skills_count}{' '}
                      {result.skills_count === 1 ? 'skill' : 'skills'}
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {result.extracted_skills.map((skill) => (
                      <span
                        key={skill}
                        className="rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-sm font-medium text-indigo-700"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                </>
              )}
            </div>
          )}
        </section>

        <aside className="h-fit rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center gap-2 text-slate-800">
            <Sparkles className="h-5 w-5 text-indigo-600" />
            <h2 className="font-semibold">About extraction</h2>
          </div>
          <p className="text-sm leading-6 text-slate-500">
            Paste a role description to identify technical skills using the
            CandidateSense AI skill catalog.
          </p>
          <div className="mt-4 rounded-lg bg-slate-50 p-3 text-sm text-slate-600">
            Extraction only runs when you select Extract Skills.
          </div>
        </aside>
      </div>
    </div>
  )
}
