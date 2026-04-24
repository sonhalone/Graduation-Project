import { TELEMETRY_CHANNELS, DRIVER_CODES, CIRCUITS, SEASONS } from '../../utils/constants.js'

export default function DataSelector({ params, onChange }) {
  const set = (key) => (e) => onChange({ ...params, [key]: e.target.value })

  const toggleChannel = (ch) => {
    const current = params.channels ? params.channels.split(',') : []
    const next = current.includes(ch)
      ? current.filter((c) => c !== ch)
      : [...current, ch]
    onChange({ ...params, channels: next.join(',') })
  }

  const activeChannels = params.channels ? params.channels.split(',') : []

  return (
    <div>
      <div className="form-row">
        <div className="form-group">
          <label>Circuit</label>
          <select value={params.circuit_id ?? ''} onChange={set('circuit_id')}>
            <option value="">Select…</option>
            {CIRCUITS.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
        <div className="form-group">
          <label>Season</label>
          <select value={params.year ?? ''} onChange={set('year')}>
            <option value="">Select…</option>
            {SEASONS.map((y) => <option key={y} value={y}>{y}</option>)}
          </select>
        </div>
        <div className="form-group">
          <label>Driver</label>
          <select value={params.driver_id ?? ''} onChange={set('driver_id')}>
            <option value="">Select…</option>
            {DRIVER_CODES.map((d) => <option key={d}>{d}</option>)}
          </select>
        </div>
        <div className="form-group">
          <label>Lap Number</label>
          <input type="number" min="1" max="80" value={params.lap_number ?? ''} onChange={set('lap_number')} />
        </div>
      </div>
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}>
        {TELEMETRY_CHANNELS.map((ch) => (
          <button
            key={ch}
            onClick={() => toggleChannel(ch)}
            style={{
              background: activeChannels.includes(ch) ? 'var(--color-primary)' : 'var(--color-surface-2)',
              color: activeChannels.includes(ch) ? '#fff' : 'var(--color-text-muted)',
              border: '1px solid var(--color-border)',
              borderRadius: 4,
              padding: '4px 12px',
              fontSize: 12,
              fontWeight: 600,
              cursor: 'pointer',
              textTransform: 'uppercase',
            }}
          >
            {ch}
          </button>
        ))}
      </div>
    </div>
  )
}
