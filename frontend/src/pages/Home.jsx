import { Link } from 'react-router-dom'
import styles from './Home.module.css'

const FEATURES = [
  {
    to: '/lap-time',
    num: '01',
    title: 'Lap Time Predictor',
    desc: 'XGBoost regression with 95% confidence intervals across all 24 circuits',
    tag: 'ML',
  },
  {
    to: '/strategy',
    num: '02',
    title: 'Strategy Simulator',
    desc: 'Tire degradation model with one-stop, two-stop, and three-stop comparisons',
    tag: 'SIM',
  },
  {
    to: '/rankings',
    num: '03',
    title: 'Driver Rankings',
    desc: 'Race pace, qualifying pace, and consistency leaderboards',
    tag: 'DATA',
  },
  {
    to: '/telemetry',
    num: '04',
    title: 'Telemetry Viewer',
    desc: 'Speed, throttle, brake and gear traces from real F1 sessions',
    tag: 'LIVE',
  },
]

export default function Home() {
  return (
    <div className={styles.page}>
      <div className={styles.layout}>
        {/* Left — Hero text */}
        <div className={styles.hero}>
          <span className={styles.overline}>Formula One · Race Engineering</span>

          <h1 className={styles.title}>
            <span className={styles.titleMain}>STRATEGY</span>
            <span className={styles.titleSub}>SIMULATOR</span>
          </h1>

          <div className={styles.divider}>
            <span className={styles.dividerLine} />
            <span className={styles.dividerDot} />
          </div>

          <p className={styles.subtitle}>
            Real F1 telemetry data via FastF1 · XGBoost lap time prediction ·
            Pit-stop strategy optimisation · Live telemetry traces
          </p>

          <div className={styles.actions}>
            <Link to="/dashboard" className={styles.ctaPrimary}>Open Dashboard</Link>
            <Link to="/lap-time" className={styles.ctaGhost}>Predict a Lap →</Link>
          </div>

          <div className={styles.meta}>
            <span className={styles.metaItem}><strong>24</strong> Circuits</span>
            <span className={styles.metaSep} />
            <span className={styles.metaItem}><strong>2021–2024</strong> Seasons</span>
            <span className={styles.metaSep} />
            <span className={styles.metaItem}><strong>XGBoost</strong> ML</span>
          </div>
        </div>

        {/* Right — Feature cards */}
        <div className={styles.features}>
          {FEATURES.map((f, i) => (
            <Link
              key={f.to}
              to={f.to}
              className={styles.featureCard}
              style={{ animationDelay: `${i * 0.07}s` }}
            >
              <div className={styles.featureHeader}>
                <span className={styles.featureNum}>{f.num}</span>
                <span className={styles.featureTag}>{f.tag}</span>
              </div>
              <h2 className={styles.featureTitle}>{f.title}</h2>
              <p className={styles.featureDesc}>{f.desc}</p>
              <span className={styles.featureArrow}>→</span>
            </Link>
          ))}
        </div>
      </div>
    </div>
  )
}
