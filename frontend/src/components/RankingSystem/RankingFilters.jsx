import { SEASONS, CIRCUITS, RANKING_METRICS } from '../../utils/constants.js'

export default function RankingFilters({ filters, onChange, tab }) {
  const set = (key) => (e) => onChange({ ...filters, [key]: e.target.value })
  const isDrivers = tab !== 'constructors'

  return (
    <div className="form-row" style={{ marginBottom: 'var(--space-lg)' }}>
      <div className="form-group">
        <label>Season</label>
        <select value={filters.season ?? ''} onChange={set('season')}>
          <option value="">Select season</option>
          {SEASONS.map((y) => <option key={y} value={y}>{y}</option>)}
        </select>
      </div>

      {isDrivers && (
        <div className="form-group">
          <label>Circuit</label>
          <select value={filters.circuit_id ?? ''} onChange={set('circuit_id')}>
            <option value="">All circuits</option>
            {CIRCUITS.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
      )}

      {isDrivers && (
        <div className="form-group">
          <label>Metric</label>
          <select value={filters.metric ?? 'RACE_PACE'} onChange={set('metric')}>
            {RANKING_METRICS.map((m) => <option key={m.value} value={m.value}>{m.label}</option>)}
          </select>
        </div>
      )}
    </div>
  )
}
