import axios from 'axios'

const baseURL =
  import.meta.env.VITE_API_BASE_URL?.trim() ||
  'http://127.0.0.1:8000'

export const api = axios.create({
  baseURL,
  timeout: 5000,
})
