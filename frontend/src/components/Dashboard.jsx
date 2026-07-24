import React, { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchComplaints } from '../store/complaintSlice'
import StatusBadge from './StatusBadge'

export default function Dashboard() {
  const dispatch = useDispatch()
  const { list } = useSelector(s => s.complaints)

  useEffect(() => {
    dispatch(fetchComplaints())
  }, [dispatch])

  return (
    <div style={{
      background: '#fff',
      borderRadius: '12px',
      border: '1px solid #e2e8f0',
      overflow: 'hidden'
    }}>
      {/* Header */}
      <div style={{
        padding: '20px 24px',
        borderBottom: '1px solid #e2e8f0',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div>
          <h2 style={{ fontSize: 18, fontWeight: 700, color: '#1e293b' }}>
            Complaints Dashboard
          </h2>
          <p style={{ fontSize: 12, color: '#64748b' }}>
            All submitted complaints
          </p>
        </div>
        <div style={{
          background: '#eff6ff',
          color: '#2563eb',
          padding: '4px 12px',
          borderRadius: '20px',
          fontSize: 13,
          fontWeight: 600
        }}>
          {list.length} Total
        </div>
      </div>

      {/* Table */}
      <div style={{ overflowX: 'auto' }}>
        {list.length === 0 ? (
          <div style={{
            padding: '60px',
            textAlign: 'center',
            color: '#94a3b8',
            fontSize: 14
          }}>
            <div style={{ fontSize: 40, marginBottom: '12px' }}>📋</div>
            No complaints yet. Submit one from Log Complaint tab!
          </div>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ background: '#f8fafc' }}>
                {['ID', 'Customer', 'Product', 'Batch', 'Category', 'Risk', 'Status', 'Date'].map(h => (
                  <th key={h} style={{
                    padding: '10px 16px',
                    textAlign: 'left',
                    fontSize: 11,
                    fontWeight: 600,
                    color: '#64748b',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em',
                    borderBottom: '1px solid #e2e8f0'
                  }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {list.map((c, i) => (
                <tr key={c.id} style={{
                  borderBottom: '1px solid #f1f5f9',
                  background: i % 2 === 0 ? '#fff' : '#fafafa'
                }}>
                  <td style={{ padding: '12px 16px', fontSize: 13, color: '#64748b' }}>#{c.id}</td>
                  <td style={{ padding: '12px 16px', fontSize: 13, fontWeight: 500, color: '#1e293b' }}>{c.customer_name}</td>
                  <td style={{ padding: '12px 16px', fontSize: 13, color: '#475569' }}>{c.product_name}</td>
                  <td style={{ padding: '12px 16px', fontSize: 13, color: '#475569' }}>{c.batch_number}</td>
                  <td style={{ padding: '12px 16px', fontSize: 13, color: '#475569' }}>{c.category || '—'}</td>
                  <td style={{ padding: '12px 16px' }}><StatusBadge label={c.risk_level || 'Unclassified'} /></td>
                  <td style={{ padding: '12px 16px' }}><StatusBadge label={c.status || 'Open'} /></td>
                  <td style={{ padding: '12px 16px', fontSize: 12, color: '#94a3b8' }}>
                    {new Date(c.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}