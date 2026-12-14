function SystemStatus() {
  return (
    <article className="panel health-panel">
      <div className="panel-header">
        <div>
          <h3>System status</h3>
          <p>Illustrative status indicators</p>
        </div>
        <span className="health-badge"><span /> DEMO</span>
      </div>

      <div className="health-row">
        <span>API service</span>
        <strong>Not connected</strong>
      </div>

      <div className="health-row">
        <span>Database</span>
        <strong>Not connected</strong>
      </div>

      <div className="health-row">
        <span>Alert receiver</span>
        <strong>Not connected</strong>
      </div>

      <div className="health-note">
        Live service monitoring will be added during backend integration.
      </div>
    </article>
  )
}

export default SystemStatus
