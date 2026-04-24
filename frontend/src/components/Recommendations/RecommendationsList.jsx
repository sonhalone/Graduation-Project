import RecommendationCard from './RecommendationCard.jsx'
import styles from './RecommendationsList.module.css'

export default function RecommendationsList({ recommendations = [], driverId, currentLap }) {
  if (!recommendations.length) {
    return <p style={{ color: 'var(--color-text-muted)' }}>No recommendations available.</p>
  }

  return (
    <div className={styles.container}>
      {driverId && currentLap && (
        <p className={styles.context}>
          Recommendations for <strong>{driverId}</strong> at Lap {currentLap}
        </p>
      )}
      <div className={styles.list}>
        {recommendations.map((rec, i) => (
          <RecommendationCard key={i} rec={rec} />
        ))}
      </div>
    </div>
  )
}
