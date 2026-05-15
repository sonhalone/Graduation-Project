import styles from './RankingTable.module.css'

export default function RankingTable({ rankings = [], type = 'drivers', onDriverClick }) {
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
                <td><span className={styles.code}>{r.constructor_name}</span></td>
                <td>{r.nationality ?? '—'}</td>
                <td className={styles.score}>{r.score?.toFixed(1)}</td>
                <td>{r.races_analyzed}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )
  }

  return (
    <div className={styles.wrapper}>
      <table className={styles.table}>
        <thead>
          <tr>
            <th>Rank</th>
            <th>Driver</th>
            <th>Constructor</th>
            <th>Score</th>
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
              <td className={styles.driver}>
                <span className={styles.name}>{r.driver_name}</span>
              </td>
              <td>{r.constructor ?? '—'}</td>
              <td className={styles.score}>{r.score?.toFixed(3)}</td>
              <td>{r.races_analyzed}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
