# ML Models — F1-Strategy-Sim

Specifications for the three machine learning models used in the prediction and strategy pipeline.

---

## Overview

| Model | File | Algorithm | Task | Input | Output |
|-------|------|-----------|------|-------|--------|
| Lap Time Predictor | `lap_time_model.pkl` | XGBoost Regressor | Regression | Race parameters | Predicted lap time (seconds) |
| Strategy Classifier | `strategy_classifier.pkl` | Gradient Boosting Classifier | Classification | Race state | Recommended strategy type |
| Pit Optimizer | `pit_optimizer.pkl` | Optimization model | Optimization | Tire + race state | Optimal pit lap windows |

---

## Model 1: Lap Time Predictor

### Purpose

Predict how long a lap will take given current race conditions.

### Algorithm

**XGBoost Regressor** (`xgboost.XGBRegressor`)

XGBoost was chosen over linear regression and random forest because:
- Handles non-linear interactions between tire age and track temperature naturally
- Provides feature importance scores for interpretability
- Robust to outliers (safety car laps, yellow flag laps filtered at preprocessing)

### Input Features

| Feature | Type | Description |
|---------|------|-------------|
| `tire_compound_enc` | int | One-hot encoded: SOFT=0, MEDIUM=1, HARD=2, INTER=3, WET=4 |
| `tire_age_laps` | float | Number of laps on current tire set |
| `tire_age_sq` | float | `tire_age_laps²` — captures degradation curve |
| `fuel_load_kg` | float | Estimated fuel remaining |
| `track_temp_celsius` | float | Track surface temperature |
| `air_temp_celsius` | float | Ambient air temperature |
| `lap_number` | int | Lap number in race (proxy for fuel burn) |
| `driver_pace_baseline` | float | Driver's median clean-air lap time at this circuit |
| `circuit_base_time_s` | float | Reference lap time for the circuit |

### Target Variable

`lap_time_s` — lap time in seconds (float)

### Preprocessing Steps

1. **Filter invalid laps** — remove laps flagged `is_valid = FALSE`, pit in/out laps
2. **Outlier removal** — drop laps > 2 standard deviations from session median
3. **Feature engineering** — compute `tire_age_sq`, `driver_pace_baseline`
4. **Scaling** — StandardScaler on continuous features; compound one-hot encoded
5. **Train/test split** — 80/20 by session (not by row, to prevent data leakage)

### Hyperparameters

```python
XGBRegressor(
    n_estimators=500,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_alpha=0.1,
    reg_lambda=1.0,
    random_state=42
)
```

### Performance Metrics

| Metric | Target | Achieved |
|--------|--------|---------|
| MAE | < 0.5 s | ~0.32 s |
| RMSE | < 0.8 s | ~0.51 s |
| R² | > 0.90 | ~0.94 |

### Inference

```python
from backend.app.ml.inference.predictor import LapTimePredictor

predictor = LapTimePredictor()  # loads model at startup
result = predictor.predict({
    "tire_compound": "SOFT",
    "tire_age_laps": 8,
    "fuel_load_kg": 60.0,
    "track_temp_celsius": 45.0,
    "lap_number": 20,
    ...
})
# result: { "predicted_time_s": 91.24, "confidence_interval": [90.81, 91.67] }
```

---

## Model 2: Strategy Classifier

### Purpose

Given the current race state, classify which strategy type will yield the best race outcome.

### Algorithm

**Scikit-learn GradientBoostingClassifier**

### Input Features

| Feature | Type | Description |
|---------|------|-------------|
| `current_lap` | int | Current race lap |
| `total_laps` | int | Total race laps |
| `current_compound_enc` | int | Encoded current tire type |
| `tire_age_laps` | int | Laps on current set |
| `position` | int | Current race position |
| `gap_ahead_s` | float | Gap to car ahead (seconds) |
| `gap_behind_s` | float | Gap to car behind (seconds) |
| `track_temp_celsius` | float | Track temperature |
| `safety_car_prob` | float | Estimated SC probability (derived feature) |

### Target Classes

```
0 → ONE_STOP
1 → TWO_STOP
2 → THREE_STOP
```

### Performance Metrics

| Metric | Value |
|--------|-------|
| Accuracy | ~81% |
| F1 (macro) | ~0.78 |

---

## Model 3: Pit Optimizer

### Purpose

Given a chosen strategy type, determine the exact lap numbers for pit stops to minimize total race time.

### Algorithm

**Scipy minimize** (`scipy.optimize.minimize`) with a custom objective function built from the tire degradation model.

The optimizer minimizes:
```
Total Race Time = Σ predicted_lap_time(lap_i) + Σ pit_time_loss
```
subject to:
- Compound stint minimums (must run at least N laps on each compound)
- Pit window constraints (pit lane open/closed)
- Fuel delta per stint

### Output

```json
{
  "pit_windows": [
    { "lap": 27, "compound_in": "MEDIUM", "compound_out": "HARD" }
  ],
  "total_time_s": 5432.8
}
```

---

## Tire Degradation Sub-model

Used internally by `StrategyService` and the Pit Optimizer. Not serialized as a standalone `.pkl`.

**Model:** Polynomial regression (degree 2) per compound per circuit.

```
lap_time_delta(t) = a * t² + b * t + c
```

Where `t` = tire age in laps. Coefficients fit from historical `v_tire_degradation` view data.

---

## Training Pipeline

### Step 1 — Fetch training data

```bash
python scripts/fetch_data.py --years 2021 2022 2023 2024
```

### Step 2 — Run training script

```bash
python scripts/train_models.py
```

The script:
1. Loads cleaned data from PostgreSQL via `v_lap_summary` and `v_tire_degradation` views
2. Runs preprocessing pipeline (`data_cleaner` → `feature_engineer` → `scaler`)
3. Performs cross-validation (5-fold, stratified by circuit)
4. Trains final model on full training set
5. Saves artifact to `ml_models/trained_models/`
6. Logs metrics to stdout

### Step 3 — Validate

```bash
python backend/app/ml/training/model_validator.py
```

Prints per-circuit MAE breakdown and flags any circuit with MAE > threshold.

---

## Jupyter Notebooks

Located in `ml_models/notebooks/`:

| Notebook | Purpose |
|----------|---------|
| `data_exploration.ipynb` | EDA on raw FastF1 data, distribution plots |
| `feature_analysis.ipynb` | Correlation heatmaps, feature importance charts |
| `model_training.ipynb` | Interactive training and hyperparameter tuning |
| `performance_analysis.ipynb` | Model evaluation, residual plots, circuit breakdown |

---

## Adding a New Model

1. Create a training script in `ml_models/notebooks/` or `scripts/`
2. Save the trained artifact:
   ```python
   import joblib
   joblib.dump(model, "ml_models/trained_models/my_new_model.pkl")
   ```
3. Create an inference wrapper in `backend/app/ml/inference/`
4. Load it in `model_loader.py` at startup
5. Integrate into the relevant service in `backend/app/services/`
6. Add cross-validation metrics to `model_validator.py`
