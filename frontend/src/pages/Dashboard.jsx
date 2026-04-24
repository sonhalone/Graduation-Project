import { Link } from 'react-router-dom'

const STAT_CARDS = [
  { label: 'Lap Time Model', value: 'XGB',    detail: 'MAE ~0.32s',        sub: 'XGBoost Regressor',  link: '/lap-time' },
  { label: 'Strategy Acc.',  value: '81%',    detail: 'Classifier accuracy', sub: 'Scikit-learn',      link: '/strategy' },
  { label: 'Data Source',    value: 'FastF1', detail: '2021 – 2024',        sub: '4 seasons of data',  link: '/telemetry' },
  { label: 'Pit Optimizer',  value: 'Scipy',  detail: 'minimize()',         sub: 'L-BFGS-B solver',    link: '/strategy' },
]

const QUICK_START = [
  { to: '/lap-time',  step: '01', label: 'Predict a lap time', desc: 'Choose circuit, driver, and tire compound' },
  { to: '/strategy',  step: '02', label: 'Simulate a strategy', desc: 'Compare one-stop vs two-stop race plans' },
  { to: '/rankings',  step: '03', label: 'Browse driver rankings', desc: 'Ranked by race pace or consistency score' },
  { to: '/telemetry', step: '04', label: 'Explore telemetry', desc: 'Speed, throttle, and brake traces' },
]

const STATUS_ITEMS = [
  { name: 'Backend API',  hint: 'uvicorn backend.app.main:app --reload' },
  { name: 'ML Models',    hint: 'python scripts/train_models.py' },
  { name: 'Database',     hint: 'python scripts/setup_db.py' },
  { name: 'F1 Data',      hint: 'python scripts/fetch_data.py' },
]

export default function Dashboard() {
  return (
    <div>
      <h1 className="page-title">Dashboard</h1>

      {/* Stat cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: 12, marginBottom: 32 }}>
        {STAT_CARDS.map((c) => (
          <Link key={c.label} to={c.link} style={{ textDecoration: 'none' }}>
            <div className="card" style={{ cursor: 'pointer' }}>
              <div style={{
                fontFamily: 'var(--font-display)',
                fontSize: 10,
                fontWeight: 700,
                letterSpacing: '0.14em',
                textTransform: 'uppercase',
                color: 'var(--color-text-muted)',
                marginBottom: 10,
              }}>
                {c.label}
              </div>
              <div style={{
                fontFamily: 'var(--font-display)',
                fontSize: 42,
                fontWeight: 700,
                color: 'var(--color-primary)',
                lineHeight: 1,
                letterSpacing: '0.02em',
                marginBottom: 6,
              }}>
                {c.value}
              </div>
              <div style={{ fontFamily: 'var(--font-mono)', fontSize: 11, color: 'var(--color-text-sub)', marginBottom: 2 }}>
                {c.detail}
              </div>
              <div style={{ fontSize: 12, color: 'var(--color-text-muted)' }}>
                {c.sub}
              </div>
            </div>
          </Link>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
        {/* Quick start */}
        <div className="card">
          <h2 style={{
            fontFamily: 'var(--font-display)',
            fontSize: 16,
            fontWeight: 700,
            letterSpacing: '0.07em',
            textTransform: 'uppercase',
            color: 'var(--color-text)',
            marginBottom: 16,
          }}>
            Quick Start
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {QUICK_START.map((item) => (
              <Link
                key={item.to}
                to={item.to}
                style={{ textDecoration: 'none', display: 'flex', gap: 12, alignItems: 'flex-start', padding: '8px 0', borderBottom: '1px solid var(--color-border)' }}
              >
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: 11, color: 'var(--color-primary)', fontWeight: 700, flexShrink: 0, marginTop: 2 }}>
                  {item.step}
                </span>
                <div>
                  <div style={{ fontSize: 14, fontWeight: 600, color: 'var(--color-text)', marginBottom: 2 }}>{item.label}</div>
                  <div style={{ fontSize: 12, color: 'var(--color-text-muted)' }}>{item.desc}</div>
                </div>
              </Link>
            ))}
          </div>
        </div>

        {/* System status */}
        <div className="card">
          <h2 style={{
            fontFamily: 'var(--font-display)',
            fontSize: 16,
            fontWeight: 700,
            letterSpacing: '0.07em',
            textTransform: 'uppercase',
            color: 'var(--color-text)',
            marginBottom: 16,
          }}>
            System Status
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 0 }}>
            {STATUS_ITEMS.map((s) => (
              <div
                key={s.name}
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '10px 0',
                  borderBottom: '1px solid var(--color-border)',
                  gap: 12,
                }}
              >
                <span style={{ fontFamily: 'var(--font-display)', fontSize: 14, fontWeight: 600, letterSpacing: '0.02em', color: 'var(--color-text-sub)', flexShrink: 0 }}>
                  {s.name}
                </span>
                <code style={{ fontFamily: 'var(--font-mono)', fontSize: 11, color: 'var(--color-text-muted)', textAlign: 'right', wordBreak: 'break-all' }}>
                  {s.hint}
                </code>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
