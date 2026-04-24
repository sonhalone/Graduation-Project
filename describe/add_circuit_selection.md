## Step 1 — Updated StrategyForm to include circuit and year selection
- Modified `frontend/src/components/StrategySimulator/StrategyForm.jsx`
- Replaced `driver_id`, `session_id`, `strategy_type`, `initial_fuel_kg` with `driver_code`, `circuit_id`, `year`, `fuel_load_kg`, `track_temp_c`, `air_temp_c`
- Added Circuit dropdown (from CIRCUITS constant) and Season dropdown (from SEASONS constant)
- Why: StrategyForm was out of sync with the backend `StrategySimulateRequest` schema; aligning it enables circuit-aware strategy simulation

## Step 2 — Updated strategy form validator
- Modified `frontend/src/utils/validators.js`
- Rewrote `validateStrategyForm` to validate `driver_code`, `circuit_id`, `year`, `starting_compound`, `total_laps`, `fuel_load_kg`
- Removed unused `STRATEGY_TYPES` import and validation for removed fields
- Why: Validator must match the new form field names

## Step 3 — Adapted StrategyTimeline to new StrategyOption response format
- Modified `frontend/src/components/StrategySimulator/StrategyTimeline.jsx`
- Prop renamed from `result` to `strategy` (receives a single `StrategyOption`)
- Renders stint blocks from `strategy.stints[]` (each has `compound`, `start_lap`, `end_lap`, `laps`) instead of `pit_windows[]`
- Why: Backend `StrategySimulateResponse` returns `strategies[]` of `StrategyOption` objects with `stints`, not `pit_windows`

## Step 4 — Adapted ComparisonChart to new response format
- Modified `frontend/src/components/StrategySimulator/ComparisonChart.jsx`
- Props changed from `result` to `strategies` (array) and `recommendedType` (string)
- Renders all strategy options from the `strategies[]` array; highlights the recommended one in red
- Why: New response format provides all strategy options at the top level

## Step 5 — Updated StrategySimulation page for new response shape
- Modified `frontend/src/pages/StrategySimulation.jsx`
- Derives the recommended strategy with `data.strategies.find(s => s.strategy_type === data.recommended_strategy)`
- Summary card now shows recommended strategy type, its race time, and the circuit name + year
- Passes `strategy={recommended}` to StrategyTimeline and `strategies={data.strategies}` to ComparisonChart
- Why: `StrategySimulateResponse` no longer has top-level `total_race_time_s` or `strategy_type`; data is nested under `strategies[]`

## Step 6 — Added circuit + year selectors to TelemetryViewer DataSelector
- Modified `frontend/src/components/TelemetryViewer/DataSelector.jsx`
- Replaced the `session_id` number input with Circuit dropdown (CIRCUITS) and Season dropdown (SEASONS)
- `params` now carries `circuit_id` and `year` instead of `session_id`
- Why: Users should not need to know internal session IDs; circuit + year is the natural way to identify a race session

## Step 7 — Updated TelemetryAnalysis page and TraceOverlay component
- Modified `frontend/src/pages/TelemetryAnalysis.jsx`
  - Default params changed to `{ circuit_id: '', year: '', channels: 'speed,throttle,brake' }`
  - `handleFetch` now checks for `circuit_id` and `year` instead of `session_id`
  - Passes `circuitId` and `year` props to TraceOverlay
- Modified `frontend/src/components/TelemetryViewer/TraceOverlay.jsx`
  - Props changed from `sessionId` to `circuitId` + `year`
  - `compareTelemetry` call now sends `circuit_id` + `year` instead of `session_id`
- Why: Consistent with new DataSelector interface; session resolution happens on the backend

## Step 8 — Updated backend telemetry endpoint to accept circuit_id + year
- Modified `backend/app/api/v1/endpoints/telemetry.py`
  - Both `GET /telemetry` and `GET /telemetry/compare` now accept optional `circuit_id` + `year` as alternative to `session_id`
  - Added `_resolve_session()` helper that validates either path and raises HTTP 400 if neither is provided
- Modified `backend/app/services/telemetry_service.py`
  - Added `resolve_session_id(db, circuit_id, year)` function that looks up the race session from the `sessions` table by `circuit_id` + `year` + `session_type = 'R'`
- Why: Frontend no longer sends `session_id`; backend must resolve it from circuit + year

## Step 9 — Updated ARCHITECTURE.md
- Modified `docs/ARCHITECTURE.md`
  - Frontend component table updated to document circuit selection in LapTimePredictor, StrategySimulator, and TelemetryViewer
  - Added a "Circuit selection" note explaining the pattern
  - Added Request Lifecycle sections for Strategy Simulation and Telemetry alongside the existing Lap Time Prediction one
- Why: Architecture doc must reflect the actual component interfaces and data flows
