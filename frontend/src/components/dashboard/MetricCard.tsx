interface MetricCardProps {
  label: string
  value: string
  change: string
  icon: string
  tone: 'blue' | 'purple' | 'orange' | 'green'
}

function MetricCard({
  label,
  value,
  change,
  icon,
  tone,
}: MetricCardProps) {
  return (
    <article className="metric-card">
      <div className="metric-top">
        <span>{label}</span>
        <div className={`metric-icon ${tone}`}>{icon}</div>
      </div>

      <div className="metric-value">{value}</div>
      <div className="metric-foot">{change}</div>
    </article>
  )
}

export default MetricCard
