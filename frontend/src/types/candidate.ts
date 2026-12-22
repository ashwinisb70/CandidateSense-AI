export interface Candidate {
  _id: string
  candidate_name?: string
  email?: string
  job_role?: string
  experience?: number
  resume_filename?: string
  resume_text?: string
  resume_uploaded_at?: string
  extracted_skills?: string[]
  skills_extracted_at?: string
  [key: string]: unknown
}
