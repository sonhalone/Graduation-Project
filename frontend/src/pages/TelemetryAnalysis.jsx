import { useState, useCallback } from 'react'
import DataSelector from '../components/TelemetryViewer/DataSelector.jsx'
import TelemetryChart from '../components/TelemetryViewer/TelemetryChart.jsx'
import TraceOverlay from '../components/TelemetryViewer/TraceOverlay.jsx'
import Loading from '../components/Common/Loading.jsx'
import Button from '../components/Common/Button.jsx'
import { useApi } from '../hooks/useApi.js'
import { telemetryService } from '../services/telemetryService.js'

export default function TelemetryAnalysis() {
  const [params, setParams] = useState({ circuit_id: '', year: '', channels: 'speed,throttle,brake' })
  const [tab, setTab] = useState('single')

  const { data, loading, error, execute } = useApi(
    useCallback((p) => telemetryService.getTelemetry(p), [])
  )

  const handleFetch = () => {
    if (!params.circuit_id || !params.year || !params.driver_id || !params.lap_number) return
    execute(params)
  }

  return (
    <div>
      <h1 className="page-title">Telemetry Viewer</h1>

      <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
        {['single', 'compare'].map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            style={{
              padding: '6px 16px',
              background: tab === t ? 'var(--color-primary)' : 'var(--color-surface-2)',
              color: tab === t ? '#fff' : 'var(--color-text-muted)',
              border: '1px solid var(--color-border)',
              borderRadius: 4,
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            {t === 'single' ? 'Single Lap' : 'Driver Comparison'}
          </button>
        ))}
      </div>

      <div className="card" style={{ marginBottom: 24 }}>
        <DataSelector params={params} onChange={setParams} />
        {tab === 'single' && (
          <Button onClick={handleFetch} loading={loading}>Load Telemetry</Button>
        )}
      </div>

      {tab === 'single' && (
        <>
          {loading && (
            <Loading message="Fetching telemetry… If this is the first request for this session, FastF1 is downloading data from the CDN — this may take up to a minute." />
          )}
          {error && <p style={{ color: 'var(--color-error)' }}>{error?.response?.data?.detail ?? error?.message ?? 'Failed to load telemetry.'}</p>}
          {data && <div className="card"><TelemetryChart data={data} /></div>}
        </>
      )}

      {tab === 'compare' && (
        <div className="card">
          <TraceOverlay circuitId={params.circuit_id} year={params.year} lapNumber={params.lap_number} />
        </div>
      )}
    </div>
  )
}
