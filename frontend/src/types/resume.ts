export interface ResumeUploadResponse {
  status: 'success'
  message: string
  candidate_id: string
  filename: string
  extracted_text: string
  character_count: number
}

export interface ExtractSkillsResponse {
  status: 'success'
  candidate_id: string
  extracted_skills: string[]
  skills_count: number
}
