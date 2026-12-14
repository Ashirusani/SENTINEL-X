interface PlatformModulesProps {
  setActivePage: (page: string) => void
}

function PlatformModules({ setActivePage }: PlatformModulesProps) {
  return (
    <article className="panel quick-panel">
      <div className="panel-header">
        <div>
          <h3>Platform modules</h3>
          <p>Core operational capabilities</p>
        </div>
      </div>

      <div className="module-grid">
        <button onClick={() => setActivePage('Security Alerts')}>
          <span>◈</span>
          <strong>Alert management</strong>
          <small>Review and triage events</small>
        </button>

        <button onClick={() => setActivePage('Investigations')}>
          <span>⌕</span>
          <strong>Investigations</strong>
          <small>Coordinate case workflows</small>
        </button>

        <button onClick={() => setActivePage('Audit & Compliance')}>
          <span>▤</span>
          <strong>Audit integrity</strong>
          <small>Review governance records</small>
        </button>
      </div>
    </article>
  )
}

export default PlatformModules
