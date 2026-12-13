import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { login } from '../../api/authApi'
import { getErrorMessage } from '../../api/axios'

export default function Login() {
  const navigate = useNavigate()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await login(email, password) // step 1: password OK -> OTP emailed
      navigate('/verify-otp', {
        state: { email: email.trim().toLowerCase(), purpose: 'login', from: location.state?.from },
      })
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      <form className="card" onSubmit={submit}>
        <h1>Welcome back</h1>
        <p className="muted">Log in with your email and password. We'll email you a code.</p>
        {location.state?.message && <div className="alert success">{location.state.message}</div>}
        {error && <div className="alert error">{error}</div>}

        <label>Email</label>
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />

        <label>Password</label>
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />

        <button className="btn primary" disabled={busy}>{busy ? 'Checking...' : 'Continue'}</button>
        <p className="muted center">
          <Link to="/forgot-password">Forgot password?</Link>
        </p>
        <p className="muted center">
          New here? <Link to="/signup">Create an account</Link>
        </p>
      </form>
    </div>
  )
}