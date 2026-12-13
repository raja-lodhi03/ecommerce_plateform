import { Navigate, useLocation } from 'react-router-dom'
import { homePathFor, useAuth } from '../context/AuthContext'

/**
 * <ProtectedRoute roles={['admin']}> ... </ProtectedRoute>
 * Frontend guard: hides pages the user should not see.
 * The REAL security is still on the backend (403), this is only for good UX.
 */
export default function ProtectedRoute({ roles, children }) {
  const { user, loading } = useAuth()
  const location = useLocation()

  if (loading) return <div className="center-page">Loading...</div>
  if (!user) return <Navigate to="/login" state={{ from: location.pathname }} replace />

  if (user.must_change_password && location.pathname !== '/change-password') {
    return <Navigate to="/change-password" replace />
  }
  if (roles && !roles.includes(user.role)) {
    return <Navigate to={homePathFor(user.role)} replace />
  }
  return children
}