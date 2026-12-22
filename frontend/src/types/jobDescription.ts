export interface JobDescriptionSkillsRequest {
  job_description: string
}

export interface JobDescriptionSkillsResponse {
  status: 'success'
  extracted_skills: string[]
  skills_count: number
}
