import { useCallback, useEffect, useState } from 'react'
import {
  getSecurityAlerts,
  updateSecurityAlert,
  type SecurityAlert,
} from '../services/securityAlerts'

interface SecurityAlertsProps {
  token: string
}

function formatDate(value: string): string {
  const date = new Date(value)

  return Number.isNaN(date.getTime())
    ? 'Unknown date'
    : date.toLocaleString()
}

function SecurityAlerts({ token }: SecurityAlertsProps) {
  const [alerts, setAlerts] = useState<SecurityAlert[]>([])
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('All')
  const [notes, setNotes] = useState<Record<number, string>>({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [updatingAlertId, setUpdatingAlertId] = useState<number | null>(null)

  const loadAlerts = useCallback(async (showLoading = false) => {
    if (showLoading) {
      setLoading(true)
      setError('')
      setMessage('')
    }

    try {
      const data = await getSecurityAlerts(token)
      setAlerts(data)
      setError('')
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to load security alerts.',
      )
    } finally {
      setLoading(false)
    }
  }, [token])

  useEffect(() => {
    let active = true

    getSecurityAlerts(token)
      .then((data) => {
        if (active) {
          setAlerts(data)
          setError('')
        }
      })
      .catch((err: unknown) => {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : 'Unable to load security alerts.',
          )
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false)
        }
      })

    return () => {
      active = false
    }
  }, [token])

  const filteredAlerts = alerts.filter((alert) => {
    const event = alert.audit_event

    const searchableText = [
      alert.id,
      alert.audit_log_id,
      event?.action,
      event?.resource,
      event?.resource_id,
      event?.details,
      event?.ip_address,
      alert.review_notes,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase()

    const matchesSearch = searchableText.includes(search.toLowerCase())

    const matchesStatus =
      statusFilter === 'All' ||
      alert.investigation_status === statusFilter

    return matchesSearch && matchesStatus
  })

  const openCount = alerts.filter(
    (alert) => alert.investigation_status === 'open',
  ).length

  const investigatingCount = alerts.filter(
    (alert) => alert.investigation_status === 'investigating',
  ).length

  const resolvedCount = alerts.filter(
    (alert) => alert.investigation_status === 'resolved',
  ).length

  async function handleUpdate(alert: SecurityAlert) {
    const nextStatus =
      alert.investigation_status === 'open'
        ? 'investigating'
        : alert.investigation_status === 'investigating'
          ? 'resolved'
          : null

    if (!nextStatus) {
      return
    }

    setUpdatingAlertId(alert.id)
    setError('')
    setMessage('')

    try {
      const updatedAlert = await updateSecurityAlert(
        alert.id,
        token,
        {
          investigation_status: nextStatus,
          review_notes:
            notes[alert.id] ?? alert.review_notes ?? null,
        },
      )

      setAlerts((currentAlerts) =>
        currentAlerts.map((item) =>
          item.id === updatedAlert.id ? updatedAlert : item,
        ),
      )

      setMessage(`Alert #${alert.id} updated successfully.`)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to update this security alert.',
      )
    } finally {
      setUpdatingAlertId(null)
    }
  }

  return (
    <div className="security-alerts-page">
      <div className="alerts-summary">
        <article className="metric-card">
          <span className="metric-label">Total alerts</span>
          <strong className="metric-value">{alerts.length}</strong>
          <span className="metric-change">Backend records retrieved</span>
        </article>

        <article className="metric-card">
          <span className="metric-label">Open alerts</span>
          <strong className="metric-value">{openCount}</strong>
          <span className="metric-change">Awaiting investigation</span>
        </article>

        <article className="metric-card">
          <span className="metric-label">Investigating</span>
          <strong className="metric-value">{investigatingCount}</strong>
          <span className="metric-change">Under review</span>
        </article>

        <article className="metric-card">
          <span className="metric-label">Resolved</span>
          <strong className="metric-value">{resolvedCount}</strong>
          <span className="metric-change">Investigation completed</span>
        </article>
      </div>

      <section className="panel alerts-management-panel">
        <div className="panel-header">
          <div>
            <h3>Security alert management</h3>
            <p>Review and manage security alerts retrieved from the backend.</p>
          </div>

          <button
            type="button"
            onClick={() => void loadAlerts(true)}
            disabled={loading}
          >
            {loading ? 'Loading...' : 'Refresh alerts'}
          </button>
        </div>

        {error && (
          <p className="alerts-api-error" role="alert">
            {error}
          </p>
        )}

        {message && (
          <p className="alerts-api-success" role="status">
            {message}
          </p>
        )}

        <div className="alerts-filters">
          <input
            type="search"
            aria-label="Search alerts"
            placeholder="Search ID, event, resource, details or IP..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />

          <select
            aria-label="Filter by investigation status"
            value={statusFilter}
            onChange={(event) => setStatusFilter(event.target.value)}
          >
            <option value="All">All statuses</option>
            <option value="open">Open</option>
            <option value="investigating">Investigating</option>
            <option value="resolved">Resolved</option>
          </select>
        </div>

        <div className="alerts-results-label">
          Showing {filteredAlerts.length} of {alerts.length} retrieved alerts
          {alerts.length === 100 ? ' (latest 100 records)' : ''}
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ALERT / EVENT</th>
                <th>RESOURCE</th>
                <th>STATUS</th>
                <th>SOURCE IP</th>
                <th>TIME</th>
                <th>ACTION</th>
              </tr>
            </thead>

            <tbody>
              {loading && (
                <tr>
                  <td colSpan={6}>Loading security alerts from the backend...</td>
                </tr>
              )}

              {!loading && !error && filteredAlerts.map((alert) => {
                const event = alert.audit_event

                return (
                  <tr key={alert.id}>
                    <td>
                      <strong>
                        {event?.action ?? 'Security event unavailable'}
                      </strong>
                      <span className="table-subtitle">
                        Alert #{alert.id} · Audit #{alert.audit_log_id}
                      </span>

                      {event?.details && (
                        <span className="table-subtitle">
                          {event.details}
                        </span>
                      )}

                      <textarea
                        aria-label={`Review notes for alert ${alert.id}`}
                        placeholder="Add investigation notes..."
                        rows={2}
                        maxLength={2000}
                        value={
                          notes[alert.id] ?? alert.review_notes ?? ''
                        }
                        onChange={(event) =>
                          setNotes((current) => ({
                            ...current,
                            [alert.id]: event.target.value,
                          }))
                        }
                        disabled={alert.investigation_status === 'resolved'}
                      />
                    </td>

                    <td>
                      {event?.resource ?? 'Unavailable'}
                      {event?.resource_id && (
                        <span className="table-subtitle">
                          ID: {event.resource_id}
                        </span>
                      )}
                    </td>

                    <td>
                      <span
                        className={`status ${alert.investigation_status}`}
                      >
                        {alert.investigation_status}
                      </span>
                    </td>

                    <td>{event?.ip_address ?? 'Unavailable'}</td>

                    <td className="time-cell">
                      {formatDate(event?.created_at ?? alert.created_at)}
                    </td>

                    <td>
                      {alert.investigation_status !== 'resolved' ? (
                        <button
                          type="button"
                          onClick={() => void handleUpdate(alert)}
                          disabled={updatingAlertId !== null}
                        >
                          {updatingAlertId === alert.id
                            ? 'Updating...'
                            : alert.investigation_status === 'open'
                              ? 'Start investigation'
                              : 'Resolve alert'}
                        </button>
                      ) : (
                        <span>Completed</span>
                      )}
                    </td>
                  </tr>
                )
              })}

              {!loading && !error && filteredAlerts.length === 0 && (
                <tr>
                  <td colSpan={6}>
                    No backend security alerts match these filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      <p className="alerts-demo-note">
        Security alert records are retrieved from the SENTINEL-X backend.
        Investigation updates are submitted through the authenticated API.
      </p>
    </div>
  )
}

export default SecurityAlerts
