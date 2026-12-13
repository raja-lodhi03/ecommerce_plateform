import { Link, useNavigate } from 'react-router-dom'
import { homePathFor, useAuth } from '../context/AuthContext'

export default function Navbar() {
  const { user, signOut } = useAuth()
  const navigate = useNavigate()

  const logout = () => {
    signOut()
    navigate('/login')
  }

  return (
    <header className="navbar">
      <Link to="/" className="brand">ShopHub</Link>
      <nav>
        {!user && (
          <>
            <Link to="/login">Log in</Link>
            <Link to="/signup" className="btn primary small">Sign up</Link>
          </>
        )}
        {user && (
          <>
            {user.role !== 'customer' && <Link to={homePathFor(user.role)}>My panel</Link>}
            <span className="muted">Hi, {user.name.split(' ')[0]}</span>
            <button className="btn small" onClick={logout}>Log out</button>
          </>
        )}
      </nav>
    </header>
  )
}