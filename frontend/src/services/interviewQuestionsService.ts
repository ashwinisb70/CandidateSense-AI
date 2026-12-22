import { api } from './api'
import type {
  InterviewQuestionRequest,
  InterviewQuestionResponse,
} from '../types/interviewQuestions'

export async function generateInterviewQuestions(
  candidateId: string,
  request: InterviewQuestionRequest,
): Promise<InterviewQuestionResponse> {
  const response = await api.post<InterviewQuestionResponse>(
    `/api/v1/candidates/${encodeURIComponent(candidateId)}/interview-questions`,
    request,
  )

  return response.data
}
