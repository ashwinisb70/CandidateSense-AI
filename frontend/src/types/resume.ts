export interface ResumeUploadResponse {
  status: 'success'
  message: string
  candidate_id: string
  filename: string
  extracted_text: string
  character_count: number
}
