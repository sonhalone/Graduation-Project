import axios from 'axios'
import { API_BASE_URL } from '../utils/constants.js'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token from localStorage on every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('f1_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Normalize error shape to match API error envelope
api.interceptors.response.use(
  (res) => res,
  (err) => {
    const raw = err.response?.data?.detail
    const detail = Array.isArray(raw)
      ? raw.map((e) => e.msg ?? JSON.stringify(e)).join('; ')
      : (raw ?? err.message ?? 'Unknown error')
    const error_code = err.response?.data?.error_code ?? 'NETWORK_ERROR'
    return Promise.reject({ detail, error_code, status: err.response?.status })
  },
)

export default api
