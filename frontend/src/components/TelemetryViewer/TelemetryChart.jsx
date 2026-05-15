import PlotlyChart from '../Common/PlotlyChart.jsx'

const CHANNEL_COLORS = {
  speed: '#e10600',
  throttle: '#4caf50',
  brake: '#ff9800',
  gear: '#2196f3',
  rpm: '#9c27b0',
}

const CHANNEL_UNITS = {
  speed: 'km/h',
  throttle: '%',
  brake: '%',
  gear: '',
  rpm: 'rpm',
}

export default function TelemetryChart({ data }) {
  if (!data) return null

  const { channels = {}, sample_rate_hz = 10, driver_id, lap_number } = data
  const channelKeys = Object.keys(channels).filter((k) => k !== 'distance_m')
  const distance = channels.distance_m

  const traces = channelKeys.map((ch) => ({
    type: 'scatter',
    mode: 'lines',
    name: `${ch} (${CHANNEL_UNITS[ch] ?? ''})`,
    x: distance ?? channels[ch].map((_, i) => i / sample_rate_hz),
    y: channels[ch],
    line: { color: CHANNEL_COLORS[ch] ?? '#888', width: 1.5 },
    yaxis: ch === channelKeys[0] ? 'y' : 'y2',
  }))

  return (
    <PlotlyChart
      data={traces}
      layout={{
        title: { text: `${driver_id} — Lap ${lap_number} Telemetry`, font: { color: '#f0f0f0' } },
        paper_bgcolor: '#1a1a1a',
        plot_bgcolor: '#1a1a1a',
        font: { color: '#f0f0f0' },
        xaxis: { title: distance ? 'Distance (m)' : 'Time (s)', gridcolor: '#333' },
        yaxis: { gridcolor: '#333', side: 'left' },
        yaxis2: { gridcolor: '#333', overlaying: 'y', side: 'right' },
        legend: { bgcolor: '#1a1a1a', bordercolor: '#333' },
        margin: { t: 50, l: 60, r: 60, b: 50 },
      }}
      config={{ responsive: true, displayModeBar: true }}
      style={{ width: '100%', height: 400 }}
    />
  )
}
