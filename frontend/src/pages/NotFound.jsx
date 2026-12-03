import React from 'react'
import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="container" style={{ textAlign: 'center', marginTop: '100px' }}>
      <h1 style={{ color: '#fbbf24', fontSize: '3rem', marginBottom: '20px' }}>404</h1>
      <p className="muted" style={{ marginBottom: '20px' }}>Page not found.</p>
      <Link to="/" className="btn btn-primary">Go Home</Link>
    </div>
  )
}
