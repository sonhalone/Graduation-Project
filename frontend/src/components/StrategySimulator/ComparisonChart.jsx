import PlotlyChart from '../Common/PlotlyChart.jsx'
import { formatRaceTime } from '../../utils/formatters.js'

export default function ComparisonChart({ strategies, recommendedType }) {
  if (!strategies?.length) return null

  const labels = strategies.map((s) => s.strategy_type.replace(/_/g, ' '))
  const times = strategies.map((s) => s.total_race_time_s)
  const colors = strategies.map((s) => s.strategy_type === recommendedType ? '#e10600' : '#888')

  return (
    <PlotlyChart
      data={[{
        type: 'bar',
        x: labels,
        y: times,
        marker: { color: colors },
        text: times.map(formatRaceTime),
        textposition: 'outside',
        hovertemplate: '%{x}: %{text}<extra></extra>',
      }]}
      layout={{
        title: { text: 'Race Time Comparison', font: { color: '#f0f0f0' } },
        paper_bgcolor: '#1a1a1a',
        plot_bgcolor: '#1a1a1a',
        font: { color: '#f0f0f0' },
        xaxis: { gridcolor: '#333', zerolinecolor: '#333' },
        yaxis: {
          title: 'Total Race Time (s)',
          gridcolor: '#333',
          range: [Math.min(...times) - 30, Math.max(...times) + 60],
        },
        margin: { t: 50, l: 70, r: 20, b: 50 },
      }}
      config={{ responsive: true, displayModeBar: false }}
      style={{ width: '100%', height: 300 }}
    />
  )
}
