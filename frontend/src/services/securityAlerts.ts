import { authenticatedFetch } from './auth'

export interface AuditEvent {
  id: number
  user_id: number | null
  action: string
  resource: string
  resource_id: string | null
  details: string | null
  ip_address: string | null
  status: string
  investigation_status: string
  reviewed_by: number | null
  reviewed_at: string | null
  review_notes: string | null
  created_at: string
}

export interface SecurityAlert {
  id: number
  audit_log_id: number
  investigation_status: 'open' | 'investigating' | 'resolved'
  reviewed_by: number | null
  reviewed_at: string | null
  review_notes: string | null
  created_at: string
  audit_event: AuditEvent | null
}

export interface SecurityAlertUpdate {
  investigation_status: 'investigating' | 'resolved'
  review_notes: string | null
}

export async function getSecurityAlerts(
  token: string,
  investigationStatus = 'All',
): Promise<SecurityAlert[]> {
  const params = new URLSearchParams({
    offset: '0',
    limit: '100',
  })

  if (investigationStatus !== 'All') {
    params.set('investigation_status', investigationStatus)
  }

  const response = await authenticatedFetch(
    `/admin/security-alerts?${params.toString()}`,
    token,
  )

  if (!response.ok) {
    throw new Error(
      response.status === 401 || response.status === 403
        ? 'Your session does not have permission to view security alerts.'
        : 'Unable to retrieve security alerts from the backend.',
    )
  }

  return response.json() as Promise<SecurityAlert[]>
}

export async function updateSecurityAlert(
  alertId: number,
  token: string,
  update: SecurityAlertUpdate,
): Promise<SecurityAlert> {
  const response = await authenticatedFetch(
    `/admin/security-alerts/${alertId}`,
    token,
    {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(update),
    },
  )

  if (!response.ok) {
    if (response.status === 409) {
      throw new Error(
        'This status transition is not permitted. Refresh the alerts and try again.',
      )
    }

    throw new Error('Unable to update the security alert.')
  }

  return response.json() as Promise<SecurityAlert>
}
