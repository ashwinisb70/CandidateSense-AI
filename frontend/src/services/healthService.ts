import axios, { type AxiosRequestConfig } from 'axios'
import { api } from './api'

export interface BackendHealthResponse {
  status: string
  project_name: string
  message: string
}

export interface BackendHealthResult {
  connected: boolean
  message: string
}

export async function checkBackendHealth(
  config?: AxiosRequestConfig,
): Promise<BackendHealthResult> {
  try {
    const response = await api.get<BackendHealthResponse>(
      '/api/v1/health',
      config,
    )

    if (response.data.status !== 'ok') {
      return {
        connected: false,
        message: 'Backend responded, but its health status was not OK.',
      }
    }

    return {
      connected: true,
      message: response.data.message,
    }
  } catch (error) {
    if (axios.isCancel(error)) {
      return {
        connected: false,
        message: 'Health check was cancelled.',
      }
    }

    if (axios.isAxiosError(error)) {
      if (error.code === 'ECONNABORTED') {
        return {
          connected: false,
          message: 'Backend health check timed out.',
        }
      }

      if (!error.response) {
        return {
          connected: false,
          message: 'Cannot reach the backend. Check that it is running.',
        }
      }

      return {
        connected: false,
        message: `Backend health check failed with HTTP ${error.response.status}.`,
      }
    }

    return {
      connected: false,
      message: 'An unexpected error occurred while checking the backend.',
    }
  }
}
