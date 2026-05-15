import styles from './RankingTable.module.css'

function fmtPoints(v) {
  if (v == null) return '—'
  return v % 1 === 0 ? String(v) : v.toFixed(1)
}

export default function RankingTable({ rankings = [], type = 'drivers', metric = 'RACE_PACE', onDriverClick }) {
  if (!rankings.length) {
    return <p style={{ color: 'var(--color-text-muted)', padding: '16px 0' }}>No data. Select a season and load rankings.</p>
  }

  if (type === 'constructors') {
    return (
      <div className={styles.wrapper}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th>Rank</th>
              <th>Constructor</th>
              <th>Nationality</th>
              <th>Points</th>
              <th>Races</th>
            </tr>
          </thead>
          <tbody>
            {rankings.map((r) => (
              <tr key={r.constructor_name} className={styles.row}>
                <td className={styles.rank}>#{r.rank}</td>
                <td><span className={styles.driverName}>{r.constructor_name}</span></td>
                <td>{r.nationality ?? '—'}</td>
                <td className={styles.score}>{fmtPoints(r.score)}</td>
                <td>{r.races_analyzed}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )
  }

  const isQualifying = metric === 'QUALIFYING_PACE'
  const scoreHeader = isQualifying ? 'Best Time (s)' : 'Points'
  const fmtScore = isQualifying
    ? (v) => (v != null ? v.toFixed(3) : '—')
    : fmtPoints

  return (
    <div className={styles.wrapper}>
      <table className={styles.table}>
        <thead>
          <tr>
            <th>Rank</th>
            <th>Driver</th>
            <th>Constructor</th>
            <th>{scoreHeader}</th>
            <th>Races</th>
          </tr>
        </thead>
        <tbody>
          {rankings.map((r) => (
            <tr
              key={r.driver_code}
              className={styles.row}
              onClick={() => onDriverClick?.(r.driver_code)}
            >
              <td className={styles.rank}>#{r.rank}</td>
              <td><span className={styles.driverName}>{r.driver_name}</span></td>
              <td>{r.constructor ?? '—'}</td>
              <td className={styles.score}>{fmtScore(r.score)}</td>
              <td>{r.races_analyzed}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
