import styles from './StrategyTimeline.module.css'
import { tireColor } from '../../utils/helpers.js'

export default function StrategyTimeline({ strategy }) {
  if (!strategy) return null
  const { stints = [], pit_laps = [], strategy_type } = strategy
  const totalLaps = stints.length ? stints[stints.length - 1].end_lap : 60

  return (
    <div className={styles.container}>
      <h3 className={styles.title}>{strategy_type?.replace('_', ' ')} Strategy Timeline</h3>
      <div className={styles.track}>
        {stints.map((stint, i) => {
          const width = (stint.laps / totalLaps) * 100
          return (
            <div
              key={i}
              className={styles.stint}
              style={{ width: `${width}%`, background: tireColor(stint.compound) }}
              title={`${stint.compound}: Laps ${stint.start_lap}–${stint.end_lap}`}
            >
              <span className={styles.stintLabel}>{stint.compound}</span>
            </div>
          )
        })}
      </div>

      <div className={styles.stops}>
        {pit_laps.map((lap, i) => (
          <div key={i} className={styles.stop}>
            <div className={styles.stopLap}>Lap {lap}</div>
            <div className={styles.stopInfo}>
              <span className="tire-badge">{stints[i]?.compound}</span>
              → <span className="tire-badge">{stints[i + 1]?.compound}</span>
            </div>
            <div className={styles.stopTime}>+22.0s pit loss</div>
          </div>
        ))}
      </div>
    </div>
  )
}
