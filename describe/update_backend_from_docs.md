# Backend Update — Aligned with docs/

Session: 2026-04-12. Updated the entire backend to match the API reference, architecture, and ML model documentation.

---

## Step 1 — Updated Pydantic schemas

- Modified `backend/app/schemas/lap_time.py`
  - Added `LapHistoryItem` and `LapTimeHistoryResponse` for the `GET /lap-times/history` endpoint
- Modified `backend/app/schemas/strategy.py`
  - Added `StrategyComparisonItem` and `StrategyComparisonResponse` for `GET /strategies/comparison`
- Modified `backend/app/schemas/ranking.py`
  - Added `DriverRankingEntry`, `DriverRankingsResponse`, `ConstructorRankingEntry`, `ConstructorRankingsResponse`, `DriverStatsResponse` for the split `/rankings/drivers`, `/rankings/constructors`, and `/rankings/drivers/{id}/stats` endpoints
- Modified `backend/app/schemas/telemetry.py`
  - Added `TelemetryCompareResponse` for `GET /telemetry/compare`
- Why: Existing schemas only covered a subset of the endpoints documented in `docs/API_REFERENCE.md`

## Step 2 — Updated service layer

- Modified `backend/app/services/lap_time_service.py`
  - Added `get_history()` — queries `laps` table filtered by driver/session/compound
- Modified `backend/app/services/strategy_service.py`
  - Added `compare_strategies()` — runs `_build_strategy_option` for each requested strategy type and returns delta table
- Modified `backend/app/services/ranking_service.py`
  - Added `get_driver_rankings()` — supports RACE_PACE (avg lap time), QUALIFYING_PACE (best qual time), CONSISTENCY (std dev) metrics with optional circuit filter
  - Added `get_constructor_rankings()` — aggregates race_results points per constructor per season
  - Added `get_driver_stats()` — career stats from driver_standings, race_results, and laps tables
- Modified `backend/app/services/telemetry_service.py`
  - Refactored into private helpers `_fetch_session`, `_fetch_lap`, `_fetch_telemetry`, `_filter_channels`
  - Updated `get_telemetry()` to accept optional `channels` list for selective channel filtering
  - Added `compare_telemetry()` — fetches telemetry for two drivers on the same lap
- Created `backend/app/services/data_sync_service.py`
  - `sync_session()` — fetches a FastF1 session and upserts sessions/drivers/constructors/laps/pit_stops/telemetry
  - `sync_race_results()` — upserts race finishing data
  - Why: Architecture doc requires a DataSyncService; was previously missing

## Step 3 — Updated API endpoints

- Modified `backend/app/api/v1/endpoints/lap_time.py`
  - Added `GET /lap-times/history` route
- Modified `backend/app/api/v1/endpoints/strategy.py`
  - Added `GET /strategies/comparison` route
- Modified `backend/app/api/v1/endpoints/rankings.py`
  - Added `GET /rankings/drivers` (with metric and circuit_id params)
  - Added `GET /rankings/constructors`
  - Added `GET /rankings/drivers/{driver_id}/stats`
- Modified `backend/app/api/v1/endpoints/telemetry.py`
  - Renamed `driver_code` query param to `driver_id` (matches API reference)
  - Added `channels` query param to `GET /telemetry`
  - Added `GET /telemetry/compare` route

## Step 4 — Created middleware

- Created `backend/app/middleware/__init__.py`
- Created `backend/app/middleware/auth.py`
  - `AuthMiddleware` — validates `Authorization: Bearer <token>` headers via PyJWT
  - Public paths (health, docs) always bypass auth
  - In `DEBUG=True` mode, auth is bypassed for all routes (local development)
- Created `backend/app/middleware/error_handler.py`
  - `ErrorHandlerMiddleware` — catches unhandled exceptions and returns the standard error envelope `{detail, error_code, timestamp}`
- Why: Architecture doc specifies auth and error handler middleware; both were missing

## Step 5 — Created API dependencies

- Created `backend/app/api/v1/dependencies.py`
  - `get_current_user()` — reads user payload injected by AuthMiddleware from `request.state`
  - `require_auth()` — dependency that raises 401 if no authenticated user is present
  - Re-exports `get_db` for convenience
- Why: Architecture doc requires a shared dependencies module

## Step 6 — Created ML preprocessing pipeline

- Created `backend/app/ml/preprocessing/__init__.py`
- Created `backend/app/ml/preprocessing/data_cleaner.py`
  - `clean()` — removes invalid laps, out-of-bounds times, and 2-SD outliers
- Created `backend/app/ml/preprocessing/feature_engineer.py`
  - `engineer_lap_features()` — adds tire_compound_enc, tire_age_sq, driver_pace_baseline, circuit_base_time_s
  - `build_lap_feature_matrix()` — returns numpy array in the column order the model expects
  - `encode_strategy_features()` — builds feature vector for strategy classifier inference
- Created `backend/app/ml/preprocessing/scaler.py`
  - `fit_and_save()`, `load_scaler()`, `transform()` — wraps StandardScaler lifecycle

## Step 7 — Created ML model definitions

- Created `backend/app/ml/models/__init__.py`
- Created `backend/app/ml/models/lap_time_model.py`
  - XGBoost hyperparameters, `build_model()`, `train()`, `save()`, `load()`
- Created `backend/app/ml/models/strategy_classifier_model.py`
  - GradientBoostingClassifier hyperparameters and training helpers
- Created `backend/app/ml/models/pit_optimization_model.py`
  - Scipy-based pit stop optimizer with polynomial tire degradation model

## Step 8 — Created ML inference model loader

- Created `backend/app/ml/inference/model_loader.py`
  - `load_all_models()` — loads all .pkl artifacts at startup; logs which are available
  - `get(name)` — returns a loaded model by name

## Step 9 — Created model validator

- Created `backend/app/ml/training/__init__.py`
- Created `backend/app/ml/training/model_validator.py`
  - Validates the lap time model with per-circuit MAE breakdown
  - Flags circuits where MAE exceeds 0.5 s threshold
  - Run: `python backend/app/ml/training/model_validator.py`

## Step 10 — Updated main.py

- Modified `backend/app/main.py`
  - Registered `ErrorHandlerMiddleware` and `AuthMiddleware`
  - Called `load_all_models()` in the lifespan context so models are loaded at startup
- Why: Middleware and model pre-loading were missing from the application bootstrap
