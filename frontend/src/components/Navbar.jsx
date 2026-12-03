import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <nav className="navbar">
      <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
        <Link to="/" style={{ fontWeight: 'bold', fontSize: '1.2rem', color: '#fbbf24', textDecoration: 'none' }}>SecondLook</Link>
        <div className="nav-links">
          <Link to="/">Dashboard</Link>
          <Link to="/payees">Payees Vault</Link>
        </div>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
        <Link to="/check/new" className="btn btn-primary" style={{ padding: '6px 12px', fontSize: '0.9rem' }}>Check a payment</Link>
        <span className="muted">{user?.username} ({user?.role})</span>
        <button onClick={handleLogout} className="btn btn-danger" style={{ padding: '6px 10px', fontSize: '0.8rem' }}>Logout</button>
      </div>
    </nav>
  )
}
