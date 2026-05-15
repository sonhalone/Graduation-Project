## Step 1 — Removed Season and Total Laps fields from StrategyForm
- Modified `frontend/src/components/StrategySimulator/StrategyForm.jsx`
- Removed `year` and `total_laps` from DEFAULTS and the JSX form
- Removed `SEASONS` from imports
- On submit, `total_laps` is derived from `CIRCUITS.find(c => c.id === circuit_id).total_laps`
- `year` is no longer sent in the payload
- Why: Total laps is a fixed circuit property; year filter was replaced by using all historical seasons

## Step 2 — Cleaned up validator and StrategySimulation page
- Modified `frontend/src/utils/validators.js`: removed `year` and `total_laps` checks from `validateStrategyForm`
- Modified `frontend/src/pages/StrategySimulation.jsx`: removed `· {data.year}` from the Circuit display chip
- Why: Fields no longer exist in the form; displaying year in results is now meaningless

## Step 3 — Updated backend schema (removed year)
- Modified `backend/app/schemas/strategy.py`
- Removed `year` field from `StrategySimulateRequest` and `StrategySimulateResponse`
- Why: Backend no longer needs year since the query spans all historical seasons

## Step 4 — Strategy service: all-seasons base lap time + correct starting compound
- Modified `backend/app/services/strategy_service.py`
- `_get_base_lap_time`: removed `AND s.year = :year` filter so the median is computed across all historical race seasons for the driver/circuit pair
- `simulate()`: strategy compound sequences now always start with `req.starting_compound`. Logic tries to match a pre-defined sequence whose first compound matches; if none exists, substitutes `starting_compound` as the first element and keeps the remaining compounds from the default sequence
- Removed `year` from the `StrategySimulateResponse` return value
- Why: Users want a timeline that reflects their chosen starting tyre, not a hardcoded SOFT start
