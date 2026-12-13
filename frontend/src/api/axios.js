import axios from 'axios'

export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({ baseURL: API_URL })

// 1) Attach the JWT to every request (like a Spring RestTemplate interceptor)
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// 2) If the server says our token is invalid/expired, log out
api.interceptors.response.use(
  (res) => res,
  (error) => {
    const hadToken = !!localStorage.getItem('token')
    if (error.response?.status === 401 && hadToken) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  },
)

// Turns any API error into one readable message
export function getErrorMessage(error) {
  const detail = error.response?.data?.detail
  if (Array.isArray(detail)) {
    // FastAPI validation errors: [{ loc: [...], msg: '...' }]
    return detail.map((d) => d.msg.replace(/^Value error, /, '')).join('. ')
  }
  if (typeof detail === 'string') return detail
  if (!error.response) return 'Cannot reach the server. Is the backend running?'
  return 'Something went wrong. Please try again.'
}

export default api