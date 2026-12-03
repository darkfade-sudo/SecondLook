import React, { useEffect, useState } from 'react'
import api from '../api'
import Loader from '../components/Loader'

export default function Payees() {
  const [payees, setPayees] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [name, setName] = useState('')
  const [knownDomain, setKnownDomain] = useState('')
  const [verifiedPhone, setVerifiedPhone] = useState('')
  const [accountNumber, setAccountNumber] = useState('')
  const [typicalAmount, setTypicalAmount] = useState('')

  const fetchPayees = () => {
    api.get('/payees/')
      .then(res => setPayees(res.data))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchPayees()
  }, [])

  const handleAdd = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/payees/', {
        name,
        known_domain: knownDomain,
        verified_phone: verifiedPhone,
        account_number: accountNumber,
        typical_amount: typicalAmount || 0
      })
      setName('')
      setKnownDomain('')
      setVerifiedPhone('')
      setAccountNumber('')
      setTypicalAmount('')
      fetchPayees()
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to add payee')
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to remove this payee?')) return
    try {
      await api.delete(`/payees/${id}/`)
      fetchPayees()
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to delete')
    }
  }

  if (loading) return <Loader />

  return (
    <div className="container">
      <h2>Verified Payee Vault</h2>
      <p className="muted" style={{ marginBottom: '30px' }}>Bank details are hashed securely. Only the last 4 digits are shown.</p>

      {error && <div className="error" style={{ marginBottom: '20px' }}>{error}</div>}

      <div className="grid" style={{ gridTemplateColumns: '1fr 1fr', alignItems: 'start' }}>
        <div className="card">
          <h3 style={{ marginBottom: '15px' }}>Add Trusted Payee</h3>
          <form onSubmit={handleAdd} className="form">
            <div className="field">
              <label>Payee Name</label>
              <input type="text" value={name} onChange={e => setName(e.target.value)} required />
            </div>
            <div className="field">
              <label>Known Domain (e.g. supplier.com)</label>
              <input type="text" value={knownDomain} onChange={e => setKnownDomain(e.target.value)} />
            </div>
            <div className="field">
              <label>Verified Phone Number</label>
              <input type="text" value={verifiedPhone} onChange={e => setVerifiedPhone(e.target.value)} required />
            </div>
            <div className="field">
              <label>Bank Account Number</label>
              <input type="text" value={accountNumber} onChange={e => setAccountNumber(e.target.value)} required />
            </div>
            <div className="field">
              <label>Typical Amount ($)</label>
              <input type="number" value={typicalAmount} onChange={e => setTypicalAmount(e.target.value)} />
            </div>
            <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '10px' }}>Save to Vault</button>
          </form>
        </div>

        <div className="card">
          <h3 style={{ marginBottom: '15px' }}>Vault Records ({payees.length})</h3>
          {payees.length === 0 ? (
            <p className="muted">No payees in vault yet.</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Account (Last 4)</th>
                    <th>Phone</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {payees.map(p => (
                    <tr key={p.id}>
                      <td>
                        <strong>{p.name}</strong>
                        <div className="muted" style={{ fontSize: '0.8rem' }}>{p.known_domain}</div>
                      </td>
                      <td>••••{p.account_last4}</td>
                      <td>{p.verified_phone}</td>
                      <td>
                        <button onClick={() => handleDelete(p.id)} className="btn btn-danger" style={{ padding: '4px 8px', fontSize: '0.8rem' }}>Delete</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
