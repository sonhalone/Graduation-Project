import { formatLapTime, formatDelta } from '../../utils/formatters.js'
import styles from './LapTimeResults.module.css'

export default function LapTimeResults({ result }) {
  if (!result) return null
  const { predicted_lap_time_s, confidence_interval, model_version } = result

  return (
    <div className={styles.container}>
      <div className={styles.main}>
        <span className={styles.label}>Predicted Lap Time</span>
        <span className={styles.time}>{formatLapTime(predicted_lap_time_s)}</span>
        <span className={styles.seconds}>{predicted_lap_time_s?.toFixed(3)} s</span>
      </div>

      {confidence_interval && (
        <div className={styles.ci}>
          <span className={styles.ciLabel}>95% Confidence Interval</span>
          <span>
            {formatLapTime(confidence_interval.lower)} — {formatLapTime(confidence_interval.upper)}
          </span>
          <span className={styles.ciRange}>
            ± {formatDelta((confidence_interval.upper - confidence_interval.lower) / 2)}
          </span>
        </div>
      )}

      {model_version && (
        <p className={styles.version}>Model v{model_version}</p>
      )}
    </div>
  )
}
