import api from './axios'

export const signup = (data) => api.post('/api/auth/signup', data)
export const verifySignupOtp = (email, otp) => api.post('/api/auth/verify-signup-otp', { email, otp })
export const login = (email, password) => api.post('/api/auth/login', { email, password })
export const verifyLoginOtp = (email, otp) => api.post('/api/auth/verify-login-otp', { email, otp })
export const resendOtp = (email, purpose) => api.post('/api/auth/resend-otp', { email, purpose })
export const forgotPassword = (email) => api.post('/api/auth/forgot-password', { email })
export const resetPassword = (email, otp, new_password) =>
  api.post('/api/auth/reset-password', { email, otp, new_password })
export const changePassword = (current_password, new_password) =>
  api.post('/api/auth/change-password', { current_password, new_password })
export const getMe = () => api.get('/api/auth/me')