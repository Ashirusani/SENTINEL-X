interface Alert {
  id: string
  title: string
  source: string
  severity: string
  status: string
  time: string
}

interface RecentAlertsProps {
  alerts: Alert[]
  onViewAll: () => void
}

function RecentAlerts({ alerts, onViewAll }: RecentAlertsProps) {
  return (
    <article className="panel alerts-panel">
      <div className="panel-header">
        <div>
          <h3>Recent security alerts</h3>
          <p>Latest events from the demonstration environment</p>
        </div>
        <button className="text-button" onClick={onViewAll}>
          View all →
        </button>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ALERT</th>
              <th>SEVERITY</th>
              <th>STATUS</th>
              <th>TIME</th>
            </tr>
          </thead>
          <tbody>
            {alerts.map((alert) => (
              <tr key={alert.id}>
                <td>
                  <strong>{alert.title}</strong>
                  <span className="table-subtitle">
                    {alert.id} · {alert.source}
                  </span>
                </td>
                <td>
                  <span className={`severity ${alert.severity.toLowerCase()}`}>
                    {alert.severity}
                  </span>
                </td>
                <td>
                  <span className={`status ${alert.status.toLowerCase()}`}>
                    {alert.status}
                  </span>
                </td>
                <td className="time-cell">{alert.time}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </article>
  )
}

export default RecentAlerts
