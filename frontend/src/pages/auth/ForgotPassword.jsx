import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import OtpInput from '../../components/OtpInput'
import { forgotPassword, resetPassword } from '../../api/authApi'
import { getErrorMessage } from '../../api/axios'

export default function ForgotPassword() {
  const navigate = useNavigate()
  const [step, setStep] = useState(1) // 1 = enter email, 2 = enter OTP + new password
  const [email, setEmail] = useState('')
  const [otp, setOtp] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const sendCode = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await forgotPassword(email)
      setStep(2)
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  const reset = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await resetPassword(email.trim().toLowerCase(), otp, password)
      navigate('/login', { state: { message: 'Password reset. Please log in.' } })
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      {step === 1 ? (
        <form className="card" onSubmit={sendCode}>
          <h1>Forgot password</h1>
          <p className="muted">Enter your email and we'll send you a code.</p>
          {error && <div className="alert error">{error}</div>}
          <label>Email</label>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <button className="btn primary" disabled={busy}>{busy ? 'Sending...' : 'Send code'}</button>
          <p className="muted center"><Link to="/login">Back to login</Link></p>
        </form>
      ) : (
        <form className="card" onSubmit={reset}>
          <h1>Reset password</h1>
          <p className="muted">If that email is registered, a code is on its way.</p>
          {error && <div className="alert error">{error}</div>}
          <OtpInput value={otp} onChange={setOtp} />
          <label>New password</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={8} />
          <button className="btn primary" disabled={busy || otp.length !== 6}>
            {busy ? 'Saving...' : 'Reset password'}
          </button>
        </form>
      )}
    </div>
  )
}