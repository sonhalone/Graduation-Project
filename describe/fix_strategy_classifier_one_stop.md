## Step 1 — Redesigned strategy classifier heuristic
- Modified `backend/app/ml/inference/strategy_classifier.py`
- Root cause: the old rule was `total_laps <= 45 → ONE_STOP`, but the shortest
  circuit (Spa) has 44 laps and nearly every other circuit has more, so ONE_STOP
  was virtually never recommended.
- Replaced with a physics-informed **degradation pressure score**:

    pressure = (total_laps / 57) × circuit_stress × compound_deg_factor × temp_factor

  Thresholds: pressure < 0.90 → ONE_STOP · < 1.30 → TWO_STOP · ≥ 1.30 → THREE_STOP

- Added `_CIRCUIT_TIRE_STRESS` dict mapping each circuit to a stress factor
  (e.g. Monaco 0.50, Singapore 0.65, Baku 0.65, Lusail 1.10, Zandvoort 1.10)
  based on historical pit-stop frequency and tire degradation data.
- Added `_COMPOUND_DEG_FACTOR` (SOFT 1.50 · MEDIUM 1.00 · HARD 0.65) so starting
  compound influences the recommendation.
- `temp_factor` applies a ±1% per °C correction relative to the 30°C baseline.
- Added `circuit_id` parameter to `classify()` (backward-compatible default "").

## Step 2 — Passed circuit_id from strategy service to classifier
- Modified `backend/app/services/strategy_service.py`
- `simulate()` now passes `circuit_id=req.circuit_id` to `strategy_classifier.classify()`
- Why: The new heuristic needs the circuit identifier to look up tire stress.

### Expected behaviour after fix (MEDIUM compound, 30 °C)
| Circuit    | Pressure | Recommendation |
|------------|----------|----------------|
| Monaco     | 0.68     | ONE_STOP       |
| Baku       | 0.58     | ONE_STOP       |
| Spa        | 0.54     | ONE_STOP       |
| Monza      | 0.70     | ONE_STOP       |
| Bahrain    | 1.00     | TWO_STOP       |
| Barcelona  | 1.16     | TWO_STOP       |
| Zandvoort  | 1.39     | THREE_STOP (SOFT/hot) |
