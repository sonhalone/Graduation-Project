import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div style={{ textAlign: 'center', padding: '80px 0' }}>
      <div style={{ fontSize: 80, marginBottom: 16 }}>🏎</div>
      <h1 style={{ fontSize: 48, fontWeight: 700, color: 'var(--color-primary)', marginBottom: 8 }}>404</h1>
      <p style={{ color: 'var(--color-text-muted)', marginBottom: 24 }}>
        This page left the pit lane. It doesn&apos;t exist.
      </p>
      <Link
        to="/"
        style={{
          background: 'var(--color-primary)',
          color: '#fff',
          padding: '10px 24px',
          borderRadius: 6,
          fontWeight: 600,
        }}
      >
        Back to Home
      </Link>
    </div>
  )
}
