export interface SkillMatchRequest {
  job_description: string
}

export interface SkillMatchResponse {
  status: 'success'
  candidate_id: string
  job_description_skills: string[]
  resume_skills: string[]
  matched_skills: string[]
  missing_skills: string[]
  additional_skills: string[]
  match_percentage: number
  total_required_skills: number
  matched_skills_count: number
  missing_skills_count: number
}
