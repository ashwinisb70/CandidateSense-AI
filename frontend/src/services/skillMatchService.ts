import { api } from './api'
import type {
  SkillMatchRequest,
  SkillMatchResponse,
} from '../types/skillMatch'

export async function matchCandidateJobDescription(
  candidateId: string,
  jobDescription: string,
): Promise<SkillMatchResponse> {
  const response = await api.post<SkillMatchResponse>(
    `/api/v1/candidates/${encodeURIComponent(candidateId)}/match-job-description`,
    {
      job_description: jobDescription,
    } satisfies SkillMatchRequest,
  )

  return response.data
}
