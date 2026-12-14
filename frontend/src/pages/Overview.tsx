import MetricCard from '../components/dashboard/MetricCard'
import RecentAlerts from '../components/dashboard/RecentAlerts'
import OperationalActivity from '../components/dashboard/OperationalActivity'
import PlatformModules from '../components/dashboard/PlatformModules'
import SystemStatus from '../components/dashboard/SystemStatus'

interface OverviewProps {
  setActivePage: (page: string) => void
}

const alerts = [
  { id: 'ALT-2026-0081', title: 'Suspicious authentication activity', source: 'Identity monitoring', severity: 'High', status: 'Investigating', time: '2 min ago' },
  { id: 'ALT-2026-0080', title: 'Unusual network traffic pattern', source: 'Network monitoring', severity: 'Medium', status: 'Open', time: '18 min ago' },
  { id: 'ALT-2026-0079', title: 'Repeated access failures', source: 'Access control', severity: 'High', status: 'Investigating', time: '34 min ago' },
  { id: 'ALT-2026-0078', title: 'Policy configuration change', source: 'System audit', severity: 'Low', status: 'Resolved', time: '1 hr ago' },
]

const metrics = [
  { label: 'Security alerts', value: '128', change: 'Demo count', icon: '◈', tone: 'blue' },
  { label: 'Active investigations', value: '12', change: 'Demo count', icon: '⌕', tone: 'purple' },
  { label: 'Critical findings', value: '04', change: 'Demo count', icon: '⚠', tone: 'orange' },
  { label: 'System availability', value: '99.9%', change: 'Illustrative value', icon: '✓', tone: 'green' },
] as const

function Overview({ setActivePage }: OverviewProps) {
  return (
    <>
      <section className="welcome-banner">
        <div className="welcome-content">
          <div className="welcome-tag"><span /> PLATFORM OVERVIEW</div>
          <h2>Security intelligence.<br />Unified operations.</h2>
          <p>A centralized workspace for monitoring alerts, coordinating investigations and maintaining security oversight.</p>
        </div>
        <div className="welcome-art" aria-hidden="true">
          <div className="orbit orbit-one" />
          <div className="orbit orbit-two" />
          <div className="orbit orbit-three" />
          <div className="orbit-core">SX</div>
          <div className="orbit-dot dot-one" />
          <div className="orbit-dot dot-two" />
          <div className="orbit-dot dot-three" />
        </div>
        <div className="banner-index">01 / OPERATIONS</div>
      </section>

      <section className="metrics-grid" aria-label="Security metrics">
        {metrics.map((metric) => (
          <MetricCard key={metric.label} {...metric} />
        ))}
      </section>

      <section className="dashboard-grid">
        <RecentAlerts
          alerts={alerts}
          onViewAll={() => setActivePage('Security Alerts')}
        />
        <OperationalActivity />
      </section>

      <section className="bottom-grid">
        <PlatformModules setActivePage={setActivePage} />
        <SystemStatus />
      </section>
    </>
  )
}

export default Overview
