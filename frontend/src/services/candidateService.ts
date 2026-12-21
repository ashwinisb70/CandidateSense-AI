import { api } from './api'
import type { Candidate } from '../types/candidate'

export async function getCandidates(): Promise<Candidate[]> {
  const response = await api.get<Candidate[]>('/api/v1/candidates')
  return response.data
}
