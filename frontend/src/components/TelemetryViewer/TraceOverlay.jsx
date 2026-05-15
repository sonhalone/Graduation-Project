import { useState } from 'react'
import PlotlyChart from '../Common/PlotlyChart.jsx'
import { DRIVER_CODES } from '../../utils/constants.js'
import Button from '../Common/Button.jsx'
import { telemetryService } from '../../services/telemetryService.js'
import Loading from '../Common/Loading.jsx'

export default function TraceOverlay({ circuitId, year, lapNumber }) {
  const [driverA, setDriverA] = useState('VER')
  const [driverB, setDriverB] = useState('HAM')
  const [compareData, setCompareData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleCompare = async () => {
    if (!circuitId || !year || !lapNumber) return
    setLoading(true)
    setError(null)
    try {
      const result = await telemetryService.compareTelemetry({
        circuit_id: circuitId,
        year,
        driver_a: driverA,
        driver_b: driverB,
        lap_number: lapNumber,
      })
      setCompareData(result)
    } catch (e) {
      setError(e?.detail ?? e?.message ?? 'Failed to load comparison')
    } finally {
      setLoading(false)
    }
  }

  const labelA = compareData?.driver_a?.driver_code ?? driverA
  const labelB = compareData?.driver_b?.driver_code ?? driverB

  return (
    <div>
      <div className="form-row" style={{ alignItems: 'flex-end' }}>
        <div className="form-group">
          <label>Driver A</label>
          <select value={driverA} onChange={(e) => setDriverA(e.target.value)}>
            {DRIVER_CODES.map((d) => <option key={d}>{d}</option>)}
          </select>
        </div>
        <div className="form-group">
          <label>Driver B</label>
          <select value={driverB} onChange={(e) => setDriverB(e.target.value)}>
            {DRIVER_CODES.map((d) => <option key={d}>{d}</option>)}
          </select>
        </div>
        <Button onClick={handleCompare} loading={loading} size="md">Compare</Button>
      </div>

      {loading && <Loading message="Loading comparison…" />}
      {error && <p style={{ color: 'var(--color-error)' }}>{error}</p>}

      {compareData && (
        <PlotlyChart
          data={[
            {
              type: 'scatter',
              mode: 'lines',
              name: labelA,
              x: compareData.telemetry_a?.map((p) => p.distance_m),
              y: compareData.telemetry_a?.map((p) => p.speed_kmh),
              line: { color: '#e10600', width: 2 },
            },
            {
              type: 'scatter',
              mode: 'lines',
              name: labelB,
              x: compareData.telemetry_b?.map((p) => p.distance_m),
              y: compareData.telemetry_b?.map((p) => p.speed_kmh),
              line: { color: '#2196f3', width: 2 },
            },
          ]}
          layout={{
            title: {
              text: `Speed Comparison — Lap ${compareData.lap_number ?? lapNumber}${compareData.circuit_name ? ` · ${compareData.circuit_name}` : ''}`,
              font: { color: '#f0f0f0' },
            },
            paper_bgcolor: '#1a1a1a',
            plot_bgcolor:  '#1a1a1a',
            font:   { color: '#f0f0f0' },
            xaxis:  { title: 'Distance (m)', gridcolor: '#333' },
            yaxis:  { title: 'Speed (km/h)', gridcolor: '#333' },
            legend: { bgcolor: '#1a1a1a', bordercolor: '#333' },
            margin: { t: 50, l: 60, r: 20, b: 50 },
          }}
          config={{ responsive: true, displayModeBar: false }}
          style={{ width: '100%', height: 350 }}
        />
      )}
    </div>
  )
}
