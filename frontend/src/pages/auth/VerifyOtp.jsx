import { useEffect, useState } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import OtpInput from '../../components/OtpInput'
import { resendOtp, verifyLoginOtp, verifySignupOtp } from '../../api/authApi'
import { getErrorMessage } from '../../api/axios'
import { homePathFor, useAuth } from '../../context/AuthContext'

const RESEND_SECONDS = 60

/** Used for both sign-up verification and login verification (state.purpose). */
export default function VerifyOtp() {
  const { state } = useLocation()
  const navigate = useNavigate()
  const { signIn } = useAuth()
  const [otp, setOtp] = useState('')
  const [error, setError] = useState('')
  const [info, setInfo] = useState('')
  const [busy, setBusy] = useState(false)
  const [countdown, setCountdown] = useState(RESEND_SECONDS)

  useEffect(() => {
    if (countdown <= 0) return
    const t = setTimeout(() => setCountdown((c) => c - 1), 1000)
    return () => clearTimeout(t)
  }, [countdown])

  // Opened directly (e.g. after a refresh)? There is nothing to verify.
  if (!state?.email) return <Navigate to="/login" replace />
  const { email, purpose, from } = state

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    setInfo('')
    setBusy(true)
    try {
      if (purpose === 'signup') {
        await verifySignupOtp(email, otp)
        navigate('/login', { replace: true, state: { message: 'Email verified. Please log in.' } })
      } else {
        const { data } = await verifyLoginOtp(email, otp)
        signIn(data.access_token, data.user)
        if (data.user.must_change_password) navigate('/change-password', { replace: true })
        else navigate(from || homePathFor(data.user.role), { replace: true })
      }
    } catch (err) {
      setError(getErrorMessage(err))
      setOtp('')
    } finally {
      setBusy(false)
    }
  }

  const resend = async () => {
    setError('')
    setInfo('')
    try {
      await resendOtp(email, purpose)
      setInfo('A new code has been sent.')
      setCountdown(RESEND_SECONDS)
    } catch (err) {
      setError(getErrorMessage(err))
    }
  }

  return (
    <div className="auth-page">
      <form className="card" onSubmit={submit}>
        <h1>Enter the code</h1>
        <p className="muted">
          We sent a 6-digit code to <strong>{email}</strong>. It is valid for 5 minutes.
        </p>
        {error && <div className="alert error">{error}</div>}
        {info && <div className="alert success">{info}</div>}

        <OtpInput value={otp} onChange={setOtp} />

        <button className="btn primary" disabled={busy || otp.length !== 6}>
          {busy ? 'Verifying...' : 'Verify'}
        </button>

        <p className="muted center">
          {countdown > 0 ? (
            <>Resend code in {countdown}s</>
          ) : (
            <button type="button" className="link-btn" onClick={resend}>Resend code</button>
          )}
        </p>
      </form>
    </div>
  )
}