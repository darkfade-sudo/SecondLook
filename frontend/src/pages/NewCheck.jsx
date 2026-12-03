import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api'
import Loader from '../components/Loader'

export default function NewCheck() {
  const [payees, setPayees] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [payeeName, setPayeeName] = useState('')
  const [amount, setAmount] = useState('')
  const [accountNumber, setAccountNumber] = useState('')
  const [requesterEmail, setRequesterEmail] = useState('')
  const [message, setMessage] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    api.get('/payees/')
      .then(res => setPayees(res.data))
      .finally(() => setLoading(false))
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const res = await api.post('/checks/', {
        payee_name: payeeName,
        amount: parseFloat(amount),
        account_number: accountNumber,
        requester_email: requesterEmail,
        message
      })
      navigate(`/checks/${res.data.id}`)
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to submit check')
    }
  }

  if (loading) return <Loader />

  return (
    <div className="container" style={{ maxWidth: '600px' }}>
      <h2>Check Payment Request</h2>
      <p className="muted" style={{ marginBottom: '30px' }}>Run an incoming payment request through the SecondLook firewall.</p>

      <div className="card">
        {error && <div className="error" style={{ marginBottom: '20px' }}>{error}</div>}
        <form onSubmit={handleSubmit} className="form">
          <div className="field">
            <label>Payee Name</label>
            <input type="text" list="payee-list" value={payeeName} onChange={e => setPayeeName(e.target.value)} required />
            <datalist id="payee-list">
              {payees.map(p => <option key={p.id} value={p.name} />)}
            </datalist>
          </div>
          <div className="field">
            <label>Amount ($)</label>
            <input type="number" step="0.01" value={amount} onChange={e => setAmount(e.target.value)} required />
          </div>
          <div className="field">
            <label>Account Number (from invoice/request)</label>
            <input type="text" value={accountNumber} onChange={e => setAccountNumber(e.target.value)} required />
          </div>
          <div className="field">
            <label>Requester Email</label>
            <input type="email" value={requesterEmail} onChange={e => setRequesterEmail(e.target.value)} required />
          </div>
          <div className="field">
            <label>Message / Invoice Note</label>
            <textarea rows="4" value={message} onChange={e => setMessage(e.target.value)}></textarea>
          </div>
          <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '10px' }}>Analyze Payment</button>
        </form>
      </div>
    </div>
  )
}
