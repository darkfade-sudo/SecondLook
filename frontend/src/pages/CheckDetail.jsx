import React, { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import api from '../api'
import Loader from '../components/Loader'
import RiskGauge from '../components/RiskGauge'

export default function CheckDetail() {
  const { id } = useParams()
  const [check, setCheck] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [spokeTo, setSpokeTo] = useState('')
  const [callbackNote, setCallbackNote] = useState('')
  const [decisionNote, setDecisionNote] = useState('')
  const [confirmedFraud, setConfirmedFraud] = useState(false)

  const fetchCheck = () => {
    api.get(`/checks/${id}/`)
      .then(res => setCheck(res.data))
      .catch(err => setError(err.response?.data?.error || 'Failed to load check'))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchCheck()
  }, [id])

  const handleVerifyCall = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post(`/checks/${id}/verify-call/`, {
        spoke_to: spokeTo,
        note: callbackNote
      })
      fetchCheck()
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to record callback')
    }
  }

  const handleDecide = async (decision) => {
    setError('')
    try {
      await api.post(`/checks/${id}/decide/`, {
        decision,
        outcome_note: decisionNote,
        confirmed_fraud: confirmedFraud
      })
      fetchCheck()
    } catch (err) {
      setError(err.response?.data?.error || 'Action failed')
    }
  }

  if (loading) return <Loader />
  if (!check) return <div className="container"><div className="error">{error || 'Check not found'}</div></div>

  const bannerText = check.verdict === 'APPROVE' ? 'Looks consistent' : check.verdict === 'VERIFY' ? 'Verify before paying' : 'Do not pay yet'

  return (
    <div className="container">
      {error && <div className="error" style={{ marginBottom: '20px' }}>{error}</div>}

      <div className={`banner banner-${check.verdict}`} style={{ marginBottom: '20px' }}>
        <strong>Verdict: {check.verdict}</strong> — {bannerText}
      </div>

      <div className="grid" style={{ gridTemplateColumns: '2fr 1fr', marginBottom: '30px', alignItems: 'start' }}>
        <div className="card">
          <h2>Payment Check #{check.id}</h2>
          <p className="muted" style={{ marginBottom: '20px' }}>Created by {check.created_by_name} on {new Date(check.created_at).toLocaleString()}</p>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginBottom: '20px' }}>
            <div>
              <span className="muted">Payee Name</span>
              <div style={{ fontWeight: 'bold', fontSize: '1.1rem' }}>{check.payee_name}</div>
            </div>
            <div>
              <span className="muted">Amount</span>
              <div style={{ fontWeight: 'bold', fontSize: '1.1rem' }}>${Number(check.amount).toLocaleString()}</div>
            </div>
            <div>
              <span className="muted">Account Last 4</span>
              <div style={{ fontWeight: 'bold' }}>••••{check.account_last4}</div>
            </div>
            <div>
              <span className="muted">Requester Email</span>
              <div style={{ fontWeight: 'bold' }}>{check.requester_email}</div>
            </div>
          </div>

          <div style={{ marginBottom: '20px' }}>
            <span className="muted">Message / Invoice Note</span>
            <div style={{ background: '#1e293b', padding: '12px', borderRadius: '6px', marginTop: '5px' }}>{check.message || 'No message provided.'}</div>
          </div>

          <h3>Risk Reasons ({check.reasons?.length || 0})</h3>
          {check.reasons?.length === 0 ? (
            <p className="muted" style={{ marginTop: '10px' }}>No risk signals detected.</p>
          ) : (
            <div style={{ marginTop: '10px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {check.reasons.map((r, i) => (
                <div key={i} className="reason">
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <strong>{r.code}</strong>
                    <span style={{ color: '#ef4444' }}>+{r.points} pts</span>
                  </div>
                  <div className="muted" style={{ fontSize: '0.9rem', marginTop: '3px' }}>{r.text}</div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <div className="card" style={{ display: 'flex', justifyContent: 'center' }}>
            <RiskGauge score={check.risk_score} verdict={check.verdict} />
          </div>

          <div className="card">
            <h3 style={{ marginBottom: '15px' }}>Callback Verification</h3>
            {check.payee_phone ? (
              <p style={{ marginBottom: '15px', fontSize: '0.95rem' }}>
                Call this number from your vault: <strong style={{ color: '#fbbf24' }}>{check.payee_phone}</strong>
              </p>
            ) : (
              <p style={{ marginBottom: '15px', fontSize: '0.95rem', color: '#f59e0b' }}>
                No verified number on file. Use a number from an old contract, never one from the message.
              </p>
            )}

            {check.callback_done ? (
              <div style={{ background: '#064e3b', padding: '10px', borderRadius: '6px', marginBottom: '15px' }}>
                <div style={{ fontWeight: 'bold', color: '#34d399' }}>Callback Recorded</div>
                <div className="muted" style={{ fontSize: '0.85rem' }}>Spoke to: {check.callback_spoke_to}</div>
                <div className="muted" style={{ fontSize: '0.85rem' }}>Note: {check.callback_note}</div>
              </div>
            ) : (
              <form onSubmit={handleVerifyCall} className="form">
                <div className="field">
                  <label>Spoke To</label>
                  <input type="text" value={spokeTo} onChange={e => setSpokeTo(e.target.value)} required />
                </div>
                <div className="field">
                  <label>Callback Note</label>
                  <textarea rows="2" value={callbackNote} onChange={e => setCallbackNote(e.target.value)} required></textarea>
                </div>
                <button type="submit" className="btn btn-primary" style={{ width: '100%' }}>Mark Callback Done</button>
              </form>
            )}
          </div>

          <div className="card">
            <h3 style={{ marginBottom: '15px' }}>Decision</h3>
            <div style={{ marginBottom: '15px' }}>
              <span className="muted">Current Status:</span> <strong style={{ textTransform: 'capitalize' }}>{check.status}</strong>
            </div>

            {check.status === 'pending' ? (
              <div className="form">
                <div className="field">
                  <label>Outcome Note</label>
                  <textarea rows="2" value={decisionNote} onChange={e => setDecisionNote(e.target.value)} placeholder="Reason for approval/rejection"></textarea>
                </div>
                <div className="field" style={{ display: 'flex', alignItems: 'center', gap: '10px', flexDirection: 'row' }}>
                  <input type="checkbox" id="fraud-check" checked={confirmedFraud} onChange={e => setConfirmedFraud(e.target.checked)} style={{ width: 'auto' }} />
                  <label htmlFor="fraud-check" style={{ margin: 0, cursor: 'pointer' }}>Confirmed Fraud</label>
                </div>
                <div style={{ display: 'flex', gap: '10px', marginTop: '10px' }}>
                  <button onClick={() => handleDecide('approved')} className="btn btn-primary" style={{ flex: 1 }}>Approve</button>
                  <button onClick={() => handleDecide('rejected')} className="btn btn-danger" style={{ flex: 1 }}>Reject</button>
                </div>
              </div>
            ) : (
              <div>
                <div className="muted" style={{ fontSize: '0.9rem' }}>Decided by {check.decided_by_name || 'System'}</div>
                {check.decision_note && <div style={{ marginTop: '5px', fontSize: '0.9rem' }}>"{check.decision_note}"</div>}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
