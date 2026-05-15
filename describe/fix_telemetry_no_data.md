## Root cause
`fetch_data.py` fetches laps via FastF1 by default but skips high-frequency
telemetry (requires `--telemetry` flag). The `laps` table is populated but the
`telemetry` table is empty, so `_fetch_telemetry` always returned `[]` and the
chart showed "No telemetry data available for this lap."

## Step 1 — FastF1 on-demand telemetry fetching in telemetry_service.py
- Modified `backend/app/services/telemetry_service.py`
- Added `_fetch_telemetry_live(db, lap_id, year, round_number, session_type, driver_code, lap_number)`
  - Calls `fastf1.get_session(...).load(telemetry=True)` when the DB has no data
  - Reuses the same FastF1 cache directory as `fetch_data.py` (`FASTF1_CACHE_DIR` env var)
  - Persists fetched rows to the `telemetry` table via `ON CONFLICT DO NOTHING` so
    subsequent requests for the same lap are served from the DB instantly
  - Returns `[]` gracefully on any FastF1 error (rate limit, missing session, etc.)
- Updated `_fetch_session` query to also select `round_number` and `session_type`
  (needed to call FastF1 by round number, not circuit name)
- `get_telemetry` and `compare_telemetry` now call `_fetch_telemetry_live` as a
  fallback whenever the DB query returns an empty list

## Step 2 — Better loading message in TelemetryAnalysis.jsx
- Modified `frontend/src/pages/TelemetryAnalysis.jsx`
- Loading spinner now explains that the first request for a session may take up to
  a minute while FastF1 downloads from the CDN; subsequent requests are fast
- Fixed error display to read `error?.response?.data?.detail` (axios shape) before
  falling back to `error?.message`
