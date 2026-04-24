import styles from './RankingTable.module.css'

export default function RankingTable({ rankings = [], onDriverClick }) {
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
              key={r.driver_id}
              className={styles.row}
              onClick={() => onDriverClick?.(r.driver_id)}
            >
              <td className={styles.rank}>#{r.rank}</td>
              <td className={styles.driver}>
                <span className={styles.code}>{r.driver_id}</span>
                {r.driver_name && <span className={styles.name}>{r.driver_name}</span>}
              </td>
              <td>{r.constructor}</td>
              <td className={styles.score}>{r.score?.toFixed(1)}</td>
              <td>{r.races_analyzed}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
