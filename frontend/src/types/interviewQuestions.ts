export interface InterviewQuestionRequest {
  job_description: string
  number_of_questions: number
}

export interface InterviewQuestion {
  question_id: string
  skill: string
  question: string
  difficulty: 'Beginner' | 'Intermediate' | 'Advanced'
}

export interface InterviewQuestionResponse {
  candidate_id: string
  candidate_name: string
  total_questions: number
  questions: InterviewQuestion[]
  skills_covered: string[]
}
