import PlotlyChart from '../Common/PlotlyChart.jsx'
import { formatLapTime } from '../../utils/formatters.js'

export default function LapTimeChart({ result }) {
  if (!result) return null

  const { predicted_lap_time_s, confidence_interval, comparable_laps = [] } = result

  const historicalX = comparable_laps.map((l) => l.lap_number)
  const historicalY = comparable_laps.map((l) => l.actual_time_s)

  const data = [
    {
      type: 'scatter',
      mode: 'markers',
      name: 'Historical Laps',
      x: historicalX,
      y: historicalY,
      marker: { color: 'var(--tire-medium)', size: 8 },
      hovertemplate: 'Lap %{x}: %{y:.3f}s<extra></extra>',
    },
    {
      type: 'scatter',
      mode: 'lines',
      name: 'Prediction',
      x: [Math.min(...historicalX, 0), Math.max(...historicalX, 20)],
      y: [predicted_lap_time_s, predicted_lap_time_s],
      line: { color: '#e10600', width: 2, dash: 'dot' },
    },
  ]

  if (confidence_interval) {
    data.push({
      type: 'scatter',
      mode: 'lines',
      name: 'CI Upper',
      x: [Math.min(...historicalX, 0), Math.max(...historicalX, 20)],
      y: [confidence_interval.upper, confidence_interval.upper],
      line: { color: 'rgba(225,6,0,0.3)', width: 1 },
      showlegend: false,
    })
    data.push({
      type: 'scatter',
      mode: 'lines',
      name: 'CI Lower',
      x: [Math.min(...historicalX, 0), Math.max(...historicalX, 20)],
      y: [confidence_interval.lower, confidence_interval.lower],
      line: { color: 'rgba(225,6,0,0.3)', width: 1 },
      fill: 'tonexty',
      fillcolor: 'rgba(225,6,0,0.07)',
      showlegend: false,
    })
  }

  return (
    <PlotlyChart
      data={data}
      layout={{
        title: { text: 'Predicted vs Historical Lap Times', font: { color: '#f0f0f0' } },
        paper_bgcolor: '#1a1a1a',
        plot_bgcolor: '#1a1a1a',
        font: { color: '#f0f0f0' },
        xaxis: { title: 'Lap Number', gridcolor: '#333', zerolinecolor: '#333' },
        yaxis: {
          title: 'Lap Time (s)',
          gridcolor: '#333',
          tickformat: '.3f',
        },
        legend: { bgcolor: '#1a1a1a', bordercolor: '#333' },
        margin: { t: 50, l: 60, r: 20, b: 50 },
      }}
      config={{ responsive: true, displayModeBar: false }}
      style={{ width: '100%', height: 320 }}
    />
  )
}
