# Setup Guide — Step 6: Train ML Models

Session: 2026-04-12. Implemented `scripts/train_models.py` and the full ML model directory structure.

---

## Step 1 — Created ml_models directory structure

- Created `ml_models/trained_models/` — serialized .pkl artifact output directory
- Created `ml_models/notebooks/` — Jupyter exploration notebooks directory
- Added `.gitkeep` files so directories are tracked by git
- Why: Training script needs a destination for artifacts; inference wrappers load from this path

## Step 2 — Created scripts/train_models.py

- Created `scripts/train_models.py`
- CLI args: `--db-url`, `--skip-validation`, `--min-laps`
- Loads data from three sources via SQLAlchemy:
  - `load_lap_data()` — race laps from `laps` + `sessions` + `drivers` + `weather` JSONB
  - `load_strategy_training_data()` — pit count per driver per race from `race_results` + `pit_stops`
  - `load_degradation_data()` — from the `v_tire_degradation` DB view
- Why: Step 6 in SETUP_GUIDE.md requires this script; it was missing

## Step 3 — Model 1: Lap Time Predictor

- Calls `data_cleaner.clean()` → `feature_engineer.engineer_lap_features()` → `scaler.fit_and_save()`
- 5-fold GroupKFold cross-validation stratified by circuit (prevents data leakage)
- Trains final XGBoost model on full dataset
- Prints MAE / RMSE / R² per fold and summary
- Checks thresholds from `lap_time_model.THRESHOLDS` (MAE ≤ 0.5 s, RMSE ≤ 0.8 s, R² ≥ 0.90)
- Saves `ml_models/trained_models/lap_time_model.pkl`

## Step 4 — Model 2: Strategy Classifier

- Builds training labels from pit stop counts (1 stop → ONE_STOP, 2 → TWO_STOP, 3 → THREE_STOP)
- Features: total_laps, track_temp_celsius, starting_compound_enc, avg_fuel_load
- StratifiedKFold cross-validation; prints Accuracy and F1-macro
- Saves `ml_models/trained_models/strategy_classifier.pkl`
- Skips gracefully if fewer than 30 samples are available

## Step 5 — Model 3: Pit Optimizer

- Fits degree-2 polynomial `deg_delta_s = a·t² + b·t + c` per tire compound
- Data source: `v_tire_degradation` PostgreSQL view
- Coefficients stored as a dict `{compound: (a, b, c)}`
- Saves `ml_models/trained_models/pit_optimizer.pkl`
- Falls back to `DEFAULT_DEG_COEFFS` for compounds with < 20 laps

## Step 6 — Fixed auth middleware JWT library

- Modified `backend/app/middleware/auth.py`
- Changed `import jwt` (PyJWT) to `from jose import jwt` (python-jose)
- Why: `requirements.txt` specifies `python-jose[cryptography]`, not PyJWT

## How to run

```bash
# Prerequisites: database populated with fetch_data.py
python scripts/train_models.py

# Skip per-circuit validation (faster)
python scripts/train_models.py --skip-validation

# Custom DB URL
python scripts/train_models.py --db-url postgresql://user:pass@localhost/f1_strategy
```

Artifacts output:
- `ml_models/trained_models/lap_time_model.pkl`
- `ml_models/trained_models/strategy_classifier.pkl`
- `ml_models/trained_models/pit_optimizer.pkl`
- `ml_models/trained_models/scaler.pkl`
