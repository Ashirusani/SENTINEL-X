import { useState } from 'react'
import './App.css'
import Sidebar from './components/layout/Sidebar'
import Topbar from './components/layout/Topbar'
import Overview from './pages/Overview'
import SecurityAlerts from './pages/SecurityAlerts'
import Login from './pages/Login'
import { getCurrentUser, type AuthUser } from './services/auth'

function App() {
  const [activePage, setActivePage] = useState('Overview')
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [token, setToken] = useState<string | null>(null)
  const [user, setUser] = useState<AuthUser | null>(null)

  async function handleLogin(accessToken: string) {
    const currentUser = await getCurrentUser(accessToken)

    if (!currentUser.is_active) {
      throw new Error('This account is inactive. Contact your administrator.')
    }

    if (!['admin', 'super_admin'].includes(currentUser.role)) {
      throw new Error(
        'Administrator access is required to use this dashboard.',
      )
    }

    setUser(currentUser)
    setToken(accessToken)
    setActivePage('Overview')
  }

  function handleLogout() {
    setToken(null)
    setUser(null)
    setActivePage('Overview')
    setMobileMenuOpen(false)
  }

  if (!token || !user) {
    return <Login onLogin={handleLogin} />
  }

  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
        setMobileMenuOpen={setMobileMenuOpen}
        mobileMenuOpen={mobileMenuOpen}
      />

      {mobileMenuOpen && (
        <button
          className="mobile-backdrop"
          aria-label="Close navigation"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      <main className="main-area">
        <Topbar
          activePage={activePage}
          setMobileMenuOpen={setMobileMenuOpen}
          userName={user.full_name || user.email}
          userRole={user.role}
          onLogout={handleLogout}
        />

        <div className="content">
          <div className="page-heading">
            <div>
              <div className="eyebrow">SECURITY OPERATIONS CENTER</div>
              <h1>
                {activePage === 'Overview' ? 'Security overview' : activePage}
              </h1>
              <p>
                Monitor security activity and operational intelligence from one workspace.
              </p>
            </div>

            <div className="heading-actions">
              <span className="demo-label">BACKEND CONNECTED · TEST DATA</span>
              <button className="date-button">
                ◷ &nbsp; Demo reporting period
              </button>
            </div>
          </div>

          {activePage === 'Overview' ? (
            <Overview setActivePage={setActivePage} />
          ) : activePage === 'Security Alerts' ? (
            <SecurityAlerts token={token} />
          ) : (
            <section className="panel placeholder-panel">
              <div className="placeholder-icon">◫</div>
              <h2>{activePage}</h2>
              <p>This module is part of the SENTINEL-X frontend roadmap.</p>
              <span>MODULE NOT YET CONNECTED</span>
              <button onClick={() => setActivePage('Overview')}>
                Return to overview
              </button>
            </section>
          )}

          <footer className="footer">
            <span>© 2026 SENTINEL-X · SECURITY OPERATIONS PLATFORM</span>
            <span>FRONTEND DEVELOPMENT BUILD · DEMONSTRATION ONLY</span>
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App
