import { NavLink } from 'react-router-dom'
import { useAppContext } from '../../context/AppContext.jsx'
import styles from './Sidebar.module.css'

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard',          abbr: 'DB' },
  { to: '/lap-time',  label: 'Lap Time Predictor', abbr: 'LT' },
  { to: '/strategy',  label: 'Strategy Simulator', abbr: 'SS' },
  { to: '/rankings',  label: 'Rankings',           abbr: 'RK' },
  { to: '/telemetry', label: 'Telemetry Viewer',   abbr: 'TM' },
]

export default function Sidebar() {
  const { sidebarOpen } = useAppContext()

  return (
    <aside className={`${styles.sidebar} ${sidebarOpen ? styles.open : styles.closed}`}>
      <div className={styles.section}>
        <span className={styles.sectionLabel}>Navigation</span>
      </div>
      <nav className={styles.nav}>
        {NAV_ITEMS.map(({ to, label, abbr }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `${styles.link} ${isActive ? styles.active : ''}`
            }
          >
            <span className={styles.abbr}>{abbr}</span>
            <span className={styles.label}>{label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}
