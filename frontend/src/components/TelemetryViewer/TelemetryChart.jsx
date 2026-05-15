import PlotlyChart from '../Common/PlotlyChart.jsx'

const CHANNEL_DEFS = [
  { key: 'speed',    extract: (p) => p.speed_kmh,                color: '#e10600', unit: 'km/h' },
  { key: 'throttle', extract: (p) => p.throttle_pct,             color: '#4caf50', unit: '%'    },
  { key: 'brake',    extract: (p) => (p.brake ? 100 : 0),        color: '#ff9800', unit: '%'    },
  { key: 'gear',     extract: (p) => p.gear,                     color: '#2196f3', unit: ''     },
  { key: 'rpm',      extract: (p) => p.rpm,                      color: '#9c27b0', unit: 'rpm'  },
]

export default function TelemetryChart({ data }) {
  if (!data) return null

  const { lap, telemetry = [], circuit_name } = data

  if (!telemetry.length) {
    return <p style={{ color: 'var(--color-text-muted)' }}>No telemetry data available for this lap.</p>
  }

  const distance = telemetry.map((p) => p.distance_m)

  const traces = CHANNEL_DEFS
    .map((ch) => ({ ...ch, values: telemetry.map(ch.extract) }))
    .filter((ch) => ch.values.some((v) => v != null))
    .map((ch, i) => ({
      type: 'scatter',
      mode: 'lines',
      name: ch.unit ? `${ch.key} (${ch.unit})` : ch.key,
      x: distance,
      y: ch.values,
      line: { color: ch.color, width: 1.5 },
      yaxis: i === 0 ? 'y' : 'y2',
    }))

  const driverCode = lap?.driver_code ?? ''
  const lapNumber  = lap?.lap_number  ?? ''

  return (
    <PlotlyChart
      data={traces}
      layout={{
        title: {
          text: `${driverCode} — Lap ${lapNumber}${circuit_name ? ` · ${circuit_name}` : ''}`,
          font: { color: '#f0f0f0' },
        },
        paper_bgcolor: '#1a1a1a',
        plot_bgcolor:  '#1a1a1a',
        font:    { color: '#f0f0f0' },
        xaxis:   { title: 'Distance (m)', gridcolor: '#333' },
        yaxis:   { gridcolor: '#333', side: 'left' },
        yaxis2:  { gridcolor: '#333', overlaying: 'y', side: 'right' },
        legend:  { bgcolor: '#1a1a1a', bordercolor: '#333' },
        margin:  { t: 50, l: 60, r: 60, b: 50 },
      }}
      config={{ responsive: true, displayModeBar: true }}
      style={{ width: '100%', height: 400 }}
    />
  )
}
