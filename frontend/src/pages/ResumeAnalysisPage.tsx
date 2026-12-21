import {
  AlertCircle,
  CheckCircle2,
  FileText,
  LoaderCircle,
  RefreshCw,
  Upload,
  UsersRound,
} from 'lucide-react'
import {
  useEffect,
  useRef,
  useState,
  type DragEvent,
  type ChangeEvent,
} from 'react'
import axios from 'axios'
import { PageHeader } from '../components/common/PageHeader'
import { getCandidates } from '../services/candidateService'
import { uploadCandidateResume } from '../services/resumeService'
import type { Candidate } from '../types/candidate'
import type { ResumeUploadResponse } from '../types/resume'

const MAX_FILE_SIZE = 5 * 1024 * 1024

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    if (error.code === 'ECONNABORTED') {
      return 'The resume upload timed out. Please try again.'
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

export function ResumeAnalysisPage() {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [selectedCandidateId, setSelectedCandidateId] = useState('')
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [candidateLoading, setCandidateLoading] = useState(true)
  const [candidateError, setCandidateError] = useState('')
  const [validationError, setValidationError] = useState('')
  const [uploadError, setUploadError] = useState('')
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [result, setResult] = useState<ResumeUploadResponse | null>(null)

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

  function validateAndSelect(file: File | undefined) {
    setValidationError('')
    setUploadError('')
    setResult(null)

    if (!file) {
      return
    }
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setSelectedFile(null)
      setValidationError('Please select a PDF file.')
      return
    }
    if (file.size > MAX_FILE_SIZE) {
      setSelectedFile(null)
      setValidationError('The PDF must be 5 MB or smaller.')
      return
    }
    if (file.size === 0) {
      setSelectedFile(null)
      setValidationError('The selected PDF is empty.')
      return
    }
    setSelectedFile(file)
  }

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    validateAndSelect(event.target.files?.[0])
  }

  function handleDrop(event: DragEvent<HTMLLabelElement>) {
    event.preventDefault()
    validateAndSelect(event.dataTransfer.files?.[0])
  }

  async function handleUpload() {
    setUploadError('')
    setValidationError('')
    setResult(null)

    if (!selectedCandidateId) {
      setValidationError('Select a candidate before uploading.')
      return
    }
    if (!selectedFile) {
      setValidationError('Select a PDF before uploading.')
      return
    }

    setUploading(true)
    setProgress(0)
    try {
      const uploadResult = await uploadCandidateResume(
        selectedCandidateId,
        selectedFile,
        setProgress,
      )
      setResult(uploadResult)
    } catch (error) {
      setUploadError(getErrorMessage(error))
    } finally {
      setUploading(false)
    }
  }

  function resetUpload() {
    setSelectedFile(null)
    setResult(null)
    setUploadError('')
    setValidationError('')
    setProgress(0)
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const selectedCandidate = candidates.find(
    (candidate) => candidate._id === selectedCandidateId,
  )

  return (
    <div className="min-w-0">
      <PageHeader
        title="Resume Analysis"
        description="Upload a PDF resume for an existing candidate."
      />

      <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
          {result ? (
            <div>
              <div className="mb-5 flex items-start gap-3 rounded-lg border border-emerald-200 bg-emerald-50 p-4">
                <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
                <div>
                  <h2 className="text-sm font-semibold text-emerald-900">
                    Resume uploaded successfully
                  </h2>
                  <p className="mt-1 text-sm text-emerald-700">
                    {result.message}
                  </p>
                </div>
              </div>
              <dl className="grid gap-4 sm:grid-cols-3">
                <div className="rounded-lg border border-slate-200 p-4">
                  <dt className="text-xs font-medium uppercase tracking-wide text-slate-400">
                    Candidate
                  </dt>
                  <dd className="mt-2 font-semibold text-slate-800">
                    {selectedCandidate?.candidate_name ?? 'Not provided'}
                  </dd>
                </div>
                <div className="rounded-lg border border-slate-200 p-4">
                  <dt className="text-xs font-medium uppercase tracking-wide text-slate-400">
                    Filename
                  </dt>
                  <dd className="mt-2 break-all font-semibold text-slate-800">
                    {result.filename}
                  </dd>
                </div>
                <div className="rounded-lg border border-slate-200 p-4">
                  <dt className="text-xs font-medium uppercase tracking-wide text-slate-400">
                    Extracted characters
                  </dt>
                  <dd className="mt-2 font-semibold text-slate-800">
                    {result.character_count.toLocaleString()}
                  </dd>
                </div>
              </dl>
              <button
                type="button"
                onClick={resetUpload}
                className="mt-5 inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700"
              >
                <RefreshCw className="h-4 w-4" />
                Upload another resume
              </button>
            </div>
          ) : (
            <>
              <div className="mb-5">
                <label
                  htmlFor="candidate"
                  className="mb-2 block text-sm font-medium text-slate-700"
                >
                  Candidate
                </label>
                {candidateLoading ? (
                  <div className="flex h-10 items-center gap-2 text-sm text-slate-500">
                    <LoaderCircle className="h-4 w-4 animate-spin" />
                    Loading candidates...
                  </div>
                ) : (
                  <select
                    id="candidate"
                    value={selectedCandidateId}
                    onChange={(event) => setSelectedCandidateId(event.target.value)}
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
              </div>

              <label
                htmlFor="resume-file"
                onDragOver={(event) => event.preventDefault()}
                onDrop={handleDrop}
                className="flex min-h-52 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-300 bg-slate-50 px-4 text-center hover:border-indigo-400 hover:bg-indigo-50/40"
              >
                <input
                  ref={fileInputRef}
                  id="resume-file"
                  type="file"
                  accept=".pdf,application/pdf"
                  onChange={handleFileChange}
                  className="sr-only"
                />
                <div className="mb-3 rounded-full bg-white p-3 text-indigo-600 shadow-sm">
                  <Upload className="h-6 w-6" />
                </div>
                <p className="text-sm font-semibold text-slate-800">
                  {selectedFile ? selectedFile.name : 'Choose or drag a PDF here'}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  PDF only, maximum 5 MB
                </p>
              </label>

              {(validationError || uploadError) && (
                <div className="mt-4 flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
                  <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                  {validationError || uploadError}
                </div>
              )}

              {uploading && (
                <div className="mt-4">
                  <div className="mb-2 flex items-center justify-between text-xs text-slate-500">
                    <span>Uploading resume...</span>
                    <span>{progress}%</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                    <div
                      className="h-full rounded-full bg-indigo-600 transition-all"
                      style={{ width: `${progress}%` }}
                    />
                  </div>
                </div>
              )}

              <button
                type="button"
                onClick={() => void handleUpload()}
                disabled={uploading || !selectedCandidateId || !selectedFile}
                className="mt-5 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
              >
                {uploading ? (
                  <LoaderCircle className="h-4 w-4 animate-spin" />
                ) : (
                  <Upload className="h-4 w-4" />
                )}
                {uploading ? 'Uploading...' : 'Upload resume'}
              </button>
            </>
          )}
        </section>

        <aside className="h-fit rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center gap-2 text-slate-800">
            <UsersRound className="h-5 w-5 text-indigo-600" />
            <h2 className="font-semibold">Candidate selection</h2>
          </div>
          <p className="text-sm leading-6 text-slate-500">
            Choose an existing candidate record before uploading. The resume is
            processed and associated with that candidate.
          </p>
          <div className="mt-4 flex items-center gap-2 rounded-lg bg-slate-50 p-3 text-sm text-slate-600">
            <FileText className="h-4 w-4 text-slate-400" />
            PDF resumes up to 5 MB
          </div>
        </aside>
      </div>
    </div>
  )
}
