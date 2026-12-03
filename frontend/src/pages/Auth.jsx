import React, { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Auth({ mode }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [businessName, setBusinessName] = useState('')
  const [error, setError] = useState('')
  const { login, register } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (mode === 'login') {
        await login(username, password)
      } else {
        await register(username, password, businessName)
      }
      navigate('/')
    } catch (err) {
      setError(err.response?.data?.error || 'An error occurred')
    }
  }

  return (
    <div className="container" style={{ maxWidth: '400px', marginTop: '80px' }}>
      <div className="card">
        <h2 style={{ marginBottom: '20px', color: '#fbbf24' }}>
          {mode === 'login' ? 'Sign in to SecondLook' : 'Create your business vault'}
        </h2>
        {error && <div className="error" style={{ marginBottom: '15px' }}>{error}</div>}
        <form onSubmit={handleSubmit} className="form">
          <div className="field">
            <label>Username</label>
            <input type="text" value={username} onChange={e => setUsername(e.target.value)} required />
          </div>
          {mode === 'register' && (
            <div className="field">
              <label>Business Name</label>
              <input type="text" value={businessName} onChange={e => setBusinessName(e.target.value)} required />
            </div>
          )}
          <div className="field">
            <label>Password</label>
            <input type="password" value={password} onChange={e => setPassword(e.target.value)} required />
          </div>
          <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '10px' }}>
            {mode === 'login' ? 'Sign In' : 'Register'}
          </button>
        </form>
        <p style={{ marginTop: '20px', textAlign: 'center' }} className="muted">
          {mode === 'login' ? (
            <>Don't have an account? <Link to="/register" style={{ color: '#fbbf24' }}>Register</Link></>
          ) : (
            <>Already have an account? <Link to="/login" style={{ color: '#fbbf24' }}>Sign In</Link></>
          )}
        </p>
      </div>
    </div>
  )
}
