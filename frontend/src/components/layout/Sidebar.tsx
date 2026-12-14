interface SidebarProps {
  activePage: string
  setActivePage: (page: string) => void
  setMobileMenuOpen: (open: boolean) => void
  mobileMenuOpen: boolean
}

const navigation = [
  { label: 'Overview', icon: '◫', group: 'WORKSPACE' },
  { label: 'Security Alerts', icon: '◈', group: 'WORKSPACE' },
  { label: 'Investigations', icon: '⌕', group: 'WORKSPACE' },
  { label: 'Intelligence', icon: '◎', group: 'WORKSPACE' },
  { label: 'Audit & Compliance', icon: '▤', group: 'GOVERNANCE' },
  { label: 'User Management', icon: '♙', group: 'GOVERNANCE' },
  { label: 'System Health', icon: '⌁', group: 'SYSTEM' },
]

function Sidebar({
  activePage,
  setActivePage,
  setMobileMenuOpen,
  mobileMenuOpen,
}: SidebarProps) {
  return (
    <aside className={`sidebar ${mobileMenuOpen ? 'sidebar-open' : ''}`}>
      <div className="brand">
        <div className="brand-mark">S<span>X</span></div>
        <div>
          <div className="brand-name">SENTINEL<span>-X</span></div>
          <div className="brand-caption">SECURITY OPERATIONS</div>
        </div>
      </div>

      <div className="workspace-label">WORKSPACE</div>

      <div className="workspace-switch">
        <div className="workspace-avatar">G</div>
        <div className="workspace-info">
          <strong>Global Operations</strong>
          <span>Demonstration workspace</span>
        </div>
        <span className="switch-arrow">⌄</span>
      </div>

      {['WORKSPACE', 'GOVERNANCE', 'SYSTEM'].map((group) => (
        <div className="nav-group" key={group}>
          <div className="nav-heading">{group}</div>

          {navigation
            .filter((item) => item.group === group)
            .map((item) => (
              <button
                className={`nav-item ${activePage === item.label ? 'active' : ''}`}
                key={item.label}
                onClick={() => {
                  setActivePage(item.label)
                  setMobileMenuOpen(false)
                }}
              >
                <span className="nav-icon">{item.icon}</span>
                <span>{item.label}</span>

                {item.label === 'Security Alerts' && (
                  <span className="nav-count">4</span>
                )}
              </button>
            ))}
        </div>
      ))}

      <div className="sidebar-bottom">
        <div className="environment-tag">
          <span /> DEMO ENVIRONMENT
        </div>

        <div className="profile">
          <div className="profile-avatar">SA</div>
          <div className="profile-info">
            <strong>System Analyst</strong>
            <span>Demo account</span>
          </div>
          <span className="profile-menu">···</span>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
