import React from 'react'

export default function RiskGauge({ score, verdict }) {
  const color = verdict === 'APPROVE' ? '#10b981' : verdict === 'VERIFY' ? '#f59e0b' : '#ef4444'
  const radius = 35
  const circ = 2 * Math.PI * radius
  const offset = circ - (score / 100) * circ

  return (
    <div className="gauge" style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
      <svg width="90" height="90">
        <circle cx="45" cy="45" r={radius} stroke="#334155" strokeWidth="8" fill="transparent" />
        <circle cx="45" cy="45" r={radius} stroke={color} strokeWidth="8" fill="transparent"
          strokeDasharray={circ} strokeDashoffset={offset} strokeLinecap="round"
          transform="rotate(-90 45 45)" />
        <text x="45" y="50" textAnchor="middle" fill="#f8fafc" fontSize="18" fontWeight="bold">{score}</text>
      </svg>
      <div>
        <span className={`chip chip-${verdict}`}>{verdict}</span>
        <p className="muted" style={{ marginTop: '5px', fontSize: '0.85rem' }}>Risk Score (0-100)</p>
      </div>
    </div>
  )
}
