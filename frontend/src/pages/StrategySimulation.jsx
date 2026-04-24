import { useCallback } from 'react'
import StrategyForm from '../components/StrategySimulator/StrategyForm.jsx'
import StrategyTimeline from '../components/StrategySimulator/StrategyTimeline.jsx'
import ComparisonChart from '../components/StrategySimulator/ComparisonChart.jsx'
import Loading from '../components/Common/Loading.jsx'
import { useApi } from '../hooks/useApi.js'
import { strategyService } from '../services/strategyService.js'
import { formatRaceTime } from '../utils/formatters.js'
import { CIRCUITS } from '../utils/constants.js'

export default function StrategySimulation() {
  const { data, loading, error, execute } = useApi(
    useCallback((payload) => strategyService.simulate(payload), [])
  )

  const recommended = data?.strategies?.find((s) => s.strategy_type === data.recommended_strategy)

  return (
    <div>
      <h1 className="page-title">Strategy Simulator</h1>

      <div className="card" style={{ marginBottom: 24 }}>
        <StrategyForm onSubmit={execute} loading={loading} />
      </div>

      {loading && <Loading message="Simulating race strategy…" />}

      {error && (
        <div className="card" style={{ borderColor: 'var(--color-error)' }}>
          <p style={{ color: 'var(--color-error)' }}>{error.detail ?? 'Simulation failed.'}</p>
        </div>
      )}

      {data && (
        <>
          {recommended && (
            <div className="card" style={{ marginBottom: 16, display: 'flex', alignItems: 'center', gap: 16, flexWrap: 'wrap' }}>
              <div>
                <div style={{ fontSize: 11, color: 'var(--color-text-muted)', textTransform: 'uppercase' }}>Recommended Strategy</div>
                <div style={{ fontSize: 32, fontWeight: 700, color: 'var(--color-primary)', fontFamily: 'var(--font-mono)' }}>
                  {recommended.strategy_type.replace(/_/g, ' ')}
                </div>
              </div>
              <div style={{ borderLeft: '1px solid var(--color-border)', paddingLeft: 16 }}>
                <div style={{ fontSize: 11, color: 'var(--color-text-muted)', textTransform: 'uppercase' }}>Total Race Time</div>
                <div style={{ fontSize: 24, fontWeight: 600 }}>{formatRaceTime(recommended.total_race_time_s)}</div>
              </div>
              <div style={{ borderLeft: '1px solid var(--color-border)', paddingLeft: 16 }}>
                <div style={{ fontSize: 11, color: 'var(--color-text-muted)', textTransform: 'uppercase' }}>Circuit</div>
                <div style={{ fontSize: 16, fontWeight: 600 }}>
                  {CIRCUITS.find((c) => c.id === data.circuit_id)?.name ?? data.circuit_id} · {data.year}
                </div>
              </div>
            </div>
          )}

          <div className="card" style={{ marginBottom: 16 }}>
            <StrategyTimeline strategy={recommended} />
          </div>

          <div className="card">
            <ComparisonChart strategies={data.strategies} recommendedType={data.recommended_strategy} />
          </div>
        </>
      )}
    </div>
  )
}
