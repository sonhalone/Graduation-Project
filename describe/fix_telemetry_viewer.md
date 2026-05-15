## Step 1 — Fixed circuit_id lookup mismatch in resolve_session_id
- Modified `backend/app/services/telemetry_service.py`
- Root cause: Jolpica/Ergast stores circuit IDs by their own slugs (e.g. `marina_bay`
  for Singapore, `villeneuve` for Montreal, `americas` for Austin). FastF1 stores
  EventName-normalised slugs (e.g. `singapore_grand_prix`). The frontend uses a
  third set of IDs (`singapore`, `montreal`, `austin`). The old code did an exact
  match so it never found any session.
- Added `_CIRCUIT_ID_VARIANTS` dict mapping each frontend circuit ID to all
  possible DB-side variants (covering both Jolpica and FastF1 sources).
- `resolve_session_id` now builds a safe parameterised `IN (...)` clause using all
  known variants so the query succeeds regardless of which source populated the DB.

## Step 2 — Fixed TelemetryChart to read actual API response shape
- Modified `frontend/src/components/TelemetryViewer/TelemetryChart.jsx`
- Root cause: Chart expected `data.channels` (a dict of arrays) and `data.driver_id`
  / `data.lap_number`, but the backend returns `data.telemetry` (an array of
  TelemetryPoint objects) and `data.lap.driver_code` / `data.lap.lap_number`.
- Rewrote the component to destructure `{ lap, telemetry, circuit_name }` from the
  response and map per-channel arrays directly from the telemetry point array.
  Brake (boolean in DB) is converted to 0/100 for display.
- Empty telemetry now shows a user-visible message instead of a blank chart.

## Step 3 — Fixed TraceOverlay to read actual compare response shape
- Modified `frontend/src/components/TelemetryViewer/TraceOverlay.jsx`
- Root cause: Component tried `compareData[driverA].channels.speed` but the
  backend returns `{ telemetry_a: [...], telemetry_b: [...], driver_a: {...}, driver_b: {...} }`.
- Updated both traces to use `compareData.telemetry_a.map(p => p.distance_m/speed_kmh)`
  and `compareData.telemetry_b` equivalents. Driver labels now read from
  `compareData.driver_a.driver_code` / `compareData.driver_b.driver_code`.
- Error handling now also catches `e.message` (axios wraps 4xx in `e.message`,
  not always `e.detail`).
