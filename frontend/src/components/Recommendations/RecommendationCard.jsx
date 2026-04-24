import { formatConfidence } from '../../utils/formatters.js'
import styles from './RecommendationCard.module.css'

const TYPE_LABELS = {
  PIT_NOW: 'Pit Now',
  EXTEND: 'Extend Stint',
  STAY_OUT: 'Stay Out',
}

const TYPE_COLORS = {
  PIT_NOW: 'var(--color-primary)',
  EXTEND: 'var(--color-warning)',
  STAY_OUT: 'var(--color-success)',
}

export default function RecommendationCard({ rec }) {
  const { type, confidence, reasoning, suggested_compound, laps_to_extend, predicted_position_gain } = rec

  return (
    <div className={styles.card} style={{ borderLeftColor: TYPE_COLORS[type] ?? 'var(--color-border)' }}>
      <div className={styles.header}>
        <span className={styles.type} style={{ color: TYPE_COLORS[type] }}>{TYPE_LABELS[type] ?? type}</span>
        <span className={styles.confidence}>{formatConfidence(confidence)}</span>
      </div>

      <div className={styles.confidenceBar}>
        <div className={styles.confidenceFill} style={{ width: `${(confidence ?? 0) * 100}%`, background: TYPE_COLORS[type] }} />
      </div>

      <p className={styles.reasoning}>{reasoning}</p>

      {suggested_compound && (
        <div className={styles.detail}>
          <span>Suggested: </span>
          <span className={`tire-badge ${suggested_compound}`}>{suggested_compound}</span>
        </div>
      )}
      {laps_to_extend != null && (
        <div className={styles.detail}>Extend by {laps_to_extend} laps</div>
      )}
      {predicted_position_gain != null && (
        <div className={styles.detail} style={{ color: predicted_position_gain > 0 ? 'var(--color-success)' : 'var(--color-error)' }}>
          {predicted_position_gain > 0 ? '+' : ''}{predicted_position_gain} position
        </div>
      )}
    </div>
  )
}
