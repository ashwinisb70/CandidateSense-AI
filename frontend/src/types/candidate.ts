export interface Candidate {
  _id: string
  candidate_name?: string
  email?: string
  job_role?: string
  experience?: number
  [key: string]: unknown
}
