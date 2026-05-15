import { useState, useEffect, useCallback } from 'react'
import RankingTable from '../components/RankingSystem/RankingTable.jsx'
import RankingFilters from '../components/RankingSystem/RankingFilters.jsx'
import DriverStats from '../components/RankingSystem/DriverStats.jsx'
import Loading from '../components/Common/Loading.jsx'
import { useApi } from '../hooks/useApi.js'
import { rankingService } from '../services/rankingService.js'

export default function Rankings() {
  const [filters, setFilters] = useState({ metric: 'RACE_PACE', season: 2024 })
  const [activeTab, setActiveTab] = useState('drivers')
  const [selectedDriver, setSelectedDriver] = useState(null)

  const driverApi = useApi(useCallback((p) => rankingService.getDriverRankings(p), []))
  const constructorApi = useApi(useCallback((p) => rankingService.getConstructorRankings(p), []))
  const statsApi = useApi(useCallback((id) => rankingService.getDriverStats(id), []))

  useEffect(() => {
    if (!filters.season) return
    if (activeTab === 'drivers') driverApi.execute(filters)
    else constructorApi.execute({ season: filters.season })
  }, [filters, activeTab])

  const handleDriverClick = (driverCode) => {
    setSelectedDriver(driverCode)
    statsApi.execute(driverCode)
  }

  const rankings = activeTab === 'drivers'
    ? driverApi.data?.rankings ?? []
    : constructorApi.data?.rankings ?? []

  const loading = activeTab === 'drivers' ? driverApi.loading : constructorApi.loading
  const error = activeTab === 'drivers' ? driverApi.error : constructorApi.error

  return (
    <div>
      <h1 className="page-title">Rankings</h1>

      <RankingFilters filters={filters} onChange={setFilters} tab={activeTab} />

      <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
        {['drivers', 'constructors'].map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            style={{
              padding: '6px 16px',
              background: activeTab === tab ? 'var(--color-primary)' : 'var(--color-surface-2)',
              color: activeTab === tab ? '#fff' : 'var(--color-text-muted)',
              border: '1px solid var(--color-border)',
              borderRadius: 4,
              fontWeight: 600,
              textTransform: 'capitalize',
              cursor: 'pointer',
            }}
          >
            {tab}
          </button>
        ))}
      </div>

      <div className="card">
        {loading && <Loading message="Loading rankings…" />}
        {!loading && error && (
          <p style={{ color: 'var(--color-error)' }}>{error.detail ?? 'Failed to load rankings.'}</p>
        )}
        {!loading && !error && (
          <RankingTable
            rankings={rankings}
            type={activeTab}
            metric={filters.metric}
            onDriverClick={activeTab === 'drivers' ? handleDriverClick : undefined}
          />
        )}
      </div>

      <DriverStats
        driverId={selectedDriver}
        stats={statsApi.data}
        loading={statsApi.loading}
        onClose={() => setSelectedDriver(null)}
      />
    </div>
  )
}
