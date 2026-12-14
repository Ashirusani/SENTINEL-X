interface TopbarProps {
  activePage: string
  setMobileMenuOpen: (open: boolean) => void
  userName: string
  userRole: string
  onLogout: () => void
}

function Topbar({
  activePage,
  setMobileMenuOpen,
  userName,
  userRole,
  onLogout,
}: TopbarProps) {
  const initials = userName
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join('')

  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className="mobile-menu-button"
          aria-label="Open navigation"
          onClick={() => setMobileMenuOpen(true)}
        >
          ☰
        </button>

        <div className="breadcrumb">
          SENTINEL-X <span>/</span> {activePage}
        </div>
      </div>

      <div className="topbar-right">
        <div className="system-indicator">
          <span /> DEMO SYSTEM
        </div>

        <button className="icon-button" aria-label="Notifications">
          ♧<i />
        </button>

        <div className="top-user-info">
          <strong>{userName}</strong>
          <span>{userRole.replaceAll('_', ' ')}</span>
        </div>

        <div className="top-avatar" aria-label={`Signed in as ${userName}`}>
          {initials || 'U'}
        </div>

        <button
          className="logout-button"
          type="button"
          onClick={onLogout}
          aria-label="Sign out"
          title="Sign out"
        >
          Sign out
        </button>
      </div>
    </header>
  )
}

export default Topbar
