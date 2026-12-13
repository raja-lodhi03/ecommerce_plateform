import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { changePassword } from '../../api/authApi'
import { getErrorMessage } from '../../api/axios'
import { homePathFor, useAuth } from '../../context/AuthContext'

export default function ChangePassword() {
  const { user, setUser } = useAuth()
  const navigate = useNavigate()
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await changePassword(current, next)
      setUser({ ...user, must_change_password: false })
      navigate(homePathFor(user.role), { replace: true })
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      <form className="card" onSubmit={submit}>
        <h1>Change password</h1>
        {user.must_change_password && (
          <div className="alert info">You are using a temporary password. Please choose a new one to continue.</div>
        )}
        {error && <div className="alert error">{error}</div>}
        <label>Current password</label>
        <input type="password" value={current} onChange={(e) => setCurrent(e.target.value)} required />
        <label>New password</label>
        <input type="password" value={next} onChange={(e) => setNext(e.target.value)} required minLength={8} />
        <button className="btn primary" disabled={busy}>{busy ? 'Saving...' : 'Change password'}</button>
      </form>
    </div>
  )
}