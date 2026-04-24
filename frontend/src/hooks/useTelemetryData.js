import { useState, useEffect, useRef } from 'react'
import { telemetryService } from '../services/telemetryService.js'

/**
 * Hook for fetching telemetry data for a specific lap.
 * Re-fetches whenever session_id, driver_id, or lap_number changes.
 */
export function useTelemetryData({ session_id, driver_id, lap_number, channels }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const abortRef = useRef(null)

  useEffect(() => {
    if (!session_id || !driver_id || !lap_number) return

    // Cancel any in-flight request
    if (abortRef.current) abortRef.current.abort()
    const controller = new AbortController()
    abortRef.current = controller

    setLoading(true)
    setError(null)

    telemetryService
      .getTelemetry({ session_id, driver_id, lap_number, channels })
      .then((result) => {
        if (!controller.signal.aborted) setData(result)
      })
      .catch((err) => {
        if (!controller.signal.aborted) setError(err)
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [session_id, driver_id, lap_number, channels])

  return { data, loading, error }
}
