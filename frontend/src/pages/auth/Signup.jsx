import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { signup } from '../../api/authApi'
import { getErrorMessage } from '../../api/axios'

export default function Signup() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ name: '', email: '', phone: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const update = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await signup(form)
      navigate('/verify-otp', { state: { email: form.email.trim().toLowerCase(), purpose: 'signup' } })
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      <form className="card" onSubmit={submit}>
        <h1>Create your account</h1>
        <p className="muted">Shop from many sellers in one place.</p>
        {error && <div className="alert error">{error}</div>}

        <label>Full name</label>
        <input name="name" value={form.name} onChange={update} required minLength={2} />

        <label>Email</label>
        <input name="email" type="email" value={form.email} onChange={update} required />

        <label>Phone</label>
        <input name="phone" value={form.phone} onChange={update} placeholder="10-digit mobile" required />

        <label>Password</label>
        <input name="password" type="password" value={form.password} onChange={update} required minLength={8} />
        <small className="muted">At least 8 characters, with a letter and a number.</small>

        <button className="btn primary" disabled={busy}>{busy ? 'Sending OTP...' : 'Sign up'}</button>
        <p className="muted center">
          Already have an account? <Link to="/login">Log in</Link>
        </p>
      </form>
    </div>
  )
}