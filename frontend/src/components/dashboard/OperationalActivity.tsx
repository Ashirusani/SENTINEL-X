function OperationalActivity() {
  return (
    <article className="panel activity-panel">
      <div className="panel-header">
        <div>
          <h3>Operational activity</h3>
          <p>Illustrative platform activity</p>
        </div>
        <span className="panel-menu">···</span>
      </div>

      <div className="activity-list">
        <div className="activity-item">
          <span className="activity-marker purple-marker">↗</span>
          <div>
            <strong>Investigation updated</strong>
            <p>Case INV-0024 · Demo event</p>
            <span>12 minutes ago</span>
          </div>
        </div>

        <div className="activity-item">
          <span className="activity-marker orange-marker">!</span>
          <div>
            <strong>Security alert generated</strong>
            <p>Authentication monitoring · Demo event</p>
            <span>28 minutes ago</span>
          </div>
        </div>

        <div className="activity-item">
          <span className="activity-marker green-marker">✓</span>
          <div>
            <strong>Audit verification completed</strong>
            <p>Integrity check · Demo event</p>
            <span>46 minutes ago</span>
          </div>
        </div>
      </div>

      <div className="activity-footer">DEMONSTRATION ACTIVITY FEED</div>
    </article>
  )
}

export default OperationalActivity
