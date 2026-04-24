import { useCallback } from 'react'
import LapTimeForm from '../components/LapTimePredictor/LapTimeForm.jsx'
import LapTimeResults from '../components/LapTimePredictor/LapTimeResults.jsx'
import LapTimeChart from '../components/LapTimePredictor/LapTimeChart.jsx'
import Loading from '../components/Common/Loading.jsx'
import { useApi } from '../hooks/useApi.js'
import { lapTimeService } from '../services/lapTimeService.js'

export default function LapTimePrediction() {
  const { data, loading, error, execute } = useApi(
    useCallback((payload) => lapTimeService.predict(payload), [])
  )

  return (
    <div>
      <h1 className="page-title">Lap Time Predictor</h1>

      <div className="card" style={{ marginBottom: 24 }}>
        <LapTimeForm onSubmit={execute} loading={loading} />
      </div>

      {loading && <Loading message="Running XGBoost inference…" />}

      {error && (
        <div className="card" style={{ borderColor: 'var(--color-error)' }}>
          <p style={{ color: 'var(--color-error)' }}>{error.detail ?? 'Prediction failed.'}</p>
        </div>
      )}

      {data && (
        <>
          <LapTimeResults result={data} />
          <div className="card" style={{ marginTop: 24 }}>
            <LapTimeChart result={data} />
          </div>
        </>
      )}
    </div>
  )
}
