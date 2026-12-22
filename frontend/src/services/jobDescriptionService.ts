import { api } from './api'
import type {
  JobDescriptionSkillsRequest,
  JobDescriptionSkillsResponse,
} from '../types/jobDescription'

export async function extractJobDescriptionSkills(
  jobDescription: string,
): Promise<JobDescriptionSkillsResponse> {
  const response = await api.post<JobDescriptionSkillsResponse>(
    '/api/v1/job-descriptions/extract-skills',
    {
      job_description: jobDescription,
    } satisfies JobDescriptionSkillsRequest,
  )

  return response.data
}
