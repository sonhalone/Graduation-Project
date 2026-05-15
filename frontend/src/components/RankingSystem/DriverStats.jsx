import Modal from '../Common/Modal.jsx'
import Loading from '../Common/Loading.jsx'
import { formatLapTime, formatNumber } from '../../utils/formatters.js'

export default function DriverStats({ driverId, stats, loading, onClose }) {
  const title = stats?.full_name ?? driverId ?? 'Driver Stats'

  return (
    <Modal isOpen={!!driverId} onClose={onClose} title={title}>
      {loading && <Loading message="Loading stats…" />}
      {!loading && stats && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
          <StatCard label="Best Lap" value={formatLapTime(stats.best_lap_time_s)} />
          <StatCard label="Avg Race Pace" value={formatLapTime(stats.avg_lap_time_s)} />
          <StatCard label="Total Races" value={stats.total_races} />
          <StatCard label="Total Wins" value={stats.total_wins} />
          <StatCard label="Total Points" value={formatNumber(stats.total_points)} />
          <StatCard label="Best Championship" value={stats.best_championship_position ? `P${stats.best_championship_position}` : '—'} />
        </div>
      )}
      {!loading && !stats && <p style={{ color: 'var(--color-text-muted)' }}>No stats available.</p>}
    </Modal>
  )
}

function StatCard({ label, value }) {
  return (
    <div style={{
      background: 'var(--color-surface-2)',
      border: '1px solid var(--color-border)',
      borderRadius: 8,
      padding: 16,
    }}>
      <div style={{ fontSize: 11, color: 'var(--color-text-muted)', textTransform: 'uppercase', marginBottom: 4 }}>{label}</div>
      <div style={{ fontSize: 22, fontWeight: 700, fontFamily: 'var(--font-mono)' }}>{value ?? '—'}</div>
    </div>
  )
}
