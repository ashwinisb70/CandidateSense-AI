import { api } from './api'
import type {
  ExtractSkillsResponse,
  ResumeUploadResponse,
} from '../types/resume'

export async function uploadCandidateResume(
  candidateId: string,
  file: File,
  onUploadProgress?: (percent: number) => void,
): Promise<ResumeUploadResponse> {
  const formData = new FormData()
  formData.append('resume', file)

  const response = await api.post<ResumeUploadResponse>(
    `/api/v1/candidates/${encodeURIComponent(candidateId)}/resume`,
    formData,
    {
      timeout: 120000,
      onUploadProgress: (progressEvent) => {
        if (!progressEvent.total) {
          return
        }
        onUploadProgress?.(
          Math.round((progressEvent.loaded * 100) / progressEvent.total),
        )
      },
    },
  )

  return response.data
}

export async function extractCandidateSkills(
  candidateId: string,
): Promise<ExtractSkillsResponse> {
  const response = await api.post<ExtractSkillsResponse>(
    `/api/v1/candidates/${encodeURIComponent(candidateId)}/skills/extract`,
  )

  return response.data
}
