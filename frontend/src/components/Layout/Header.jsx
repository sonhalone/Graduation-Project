import { Link, NavLink } from 'react-router-dom'
import { useAppContext } from '../../context/AppContext.jsx'
import styles from './Header.module.css'

const NAV_LINKS = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/lap-time',  label: 'Lap Time' },
  { to: '/strategy',  label: 'Strategy' },
  { to: '/rankings',  label: 'Rankings' },
  { to: '/telemetry', label: 'Telemetry' },
]

export default function Header() {
  const { setSidebarOpen } = useAppContext()

  return (
    <header className={styles.header}>
      <div className={styles.left}>
        <button
          className={styles.menuBtn}
          onClick={() => setSidebarOpen((o) => !o)}
          aria-label="Toggle sidebar"
        >
          <span className={styles.bar} />
          <span className={styles.bar} />
          <span className={styles.bar} />
        </button>
        <Link to="/" className={styles.logo}>
          <span className={styles.logoF1}>F1</span>
          <span className={styles.logoSep}>/</span>
          <span className={styles.logoName}>SIM</span>
        </Link>
      </div>

      <nav className={styles.nav}>
        {NAV_LINKS.map(({ to, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `${styles.navLink} ${isActive ? styles.navActive : ''}`
            }
          >
            {label}
          </NavLink>
        ))}
      </nav>
    </header>
  )
}
