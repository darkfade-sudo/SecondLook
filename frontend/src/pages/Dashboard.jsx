import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api'
import Loader from '../components/Loader'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [checks, setChecks] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get('/stats/'),
      api.get('/checks/')
    ]).then(([statsRes, checksRes]) => {
      setStats(statsRes.data)
      setChecks(checksRes.data)
    }).finally(() => setLoading(false))
  }, [])

  if (loading) return <Loader />

  return (
    <div className="container">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px' }}>
        <div>
          <h2>Fraud Firewall Dashboard</h2>
          <p className="muted">Protecting your outgoing payments against invoice spoofing.</p>
        </div>
        <Link to="/check/new" className="btn btn-primary">Check a Payment</Link>
      </div>

      <div className="grid" style={{ marginBottom: '40px' }}>
        <div className="stat">
          <div className="muted">Payments Checked</div>
          <div className="stat-number">{stats?.checks_total || 0}</div>
        </div>
        <div className="stat">
          <div className="muted">Held For Review</div>
          <div className="stat-number" style={{ color: '#f59e0b' }}>{stats?.held || 0}</div>
        </div>
        <div className="stat">
          <div className="muted">Fraud Confirmed</div>
          <div className="stat-number" style={{ color: '#ef4444' }}>{stats?.confirmed_fraud || 0}</div>
        </div>
        <div className="stat">
          <div className="muted">Amount Saved</div>
          <div className="stat-number" style={{ color: '#10b981' }}>${stats?.amount_saved?.toLocaleString() || 0}</div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginBottom: '20px' }}>Recent Payment Checks</h3>
        {checks.length === 0 ? (
          <p className="muted">No checks recorded yet.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Payee</th>
                  <th>Amount</th>
                  <th>Verdict</th>
                  <th>Status</th>
                  <th>Date</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {checks.map(c => (
                  <tr key={c.id}>
                    <td><strong>{c.payee_name}</strong></td>
                    <td>${Number(c.amount).toLocaleString()}</td>
                    <td><span className={`chip chip-${c.verdict}`}>{c.verdict}</span></td>
                    <td><span className="muted" style={{ textTransform: 'capitalize' }}>{c.status}</span></td>
                    <td>{new Date(c.created_at).toLocaleDateString()}</td>
                    <td><Link to={`/checks/${c.id}`} style={{ color: '#fbbf24' }}>View</Link></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
