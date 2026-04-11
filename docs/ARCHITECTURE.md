# Architecture — F1-Strategy-Sim

Detailed description of the system design, component responsibilities, and interaction patterns.

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React)                          │
│  ┌──────────────┬──────────────┬─────────────┬──────────────┐   │
│  │ Lap Time     │ Strategy     │ Ranking     │ Telemetry    │   │
│  │ Predictor    │ Simulator    │ System      │ Viewer       │   │
│  └──────────────┴──────────────┴─────────────┴──────────────┘   │
└────────────────────────────────┬────────────────────────────────┘
                                 │ HTTP/REST (JSON)
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Backend (Python FastAPI)                       │
│  ┌──────────────────────────── API Layer v1 ─────────────────┐  │
│  │  /lap-times  /strategies  /rankings  /telemetry  /recs    │  │
│  └─────────────────────┬──────────────────────────────────────┘  │
│                        │ validated Pydantic models               │
│  ┌─────────────────────▼──────────────────────────────────────┐  │
│  │                     Services Layer                         │  │
│  │  LapTimeService  StrategyService  RankingService           │  │
│  │  TelemetryService  RecommendationService  DataSyncService  │  │
│  └──────────┬──────────────────────────────┬──────────────────┘  │
│             │ ORM queries                  │ model inference      │
│  ┌──────────▼──────────┐      ┌────────────▼─────────────────┐  │
│  │   SQLAlchemy ORM    │      │       ML Pipeline            │  │
│  │   (DB models)       │      │  preprocessing → inference   │  │
│  └──────────┬──────────┘      └──────────────────────────────┘  │
└─────────────┼───────────────────────────────────────────────────┘
              │ SQL
              ▼
    ┌──────────────────────┐        ┌──────────────────────────┐
    │   PostgreSQL DB      │        │   FastF1 Library         │
    │  race / telemetry /  │◄───────│  (F1 data source)        │
    │  lap / pit stop data │  sync  └──────────────────────────┘
    └──────────────────────┘
```

---

## Layer Responsibilities

### 1. Frontend (React)

The UI is a single-page application organized by feature domain.

| Component | Responsibility |
|-----------|---------------|
| `LapTimePredictor/` | Form input for parameters (driver, tire, fuel, temp); displays predicted lap time + confidence chart |
| `StrategySimulator/` | Race scenario config; pit-stop timeline; one-stop vs two-stop comparison chart |
| `RankingSystem/` | Driver / constructor leaderboards with filters and detailed stat panels |
| `TelemetryViewer/` | Speed, throttle/brake traces, tire data — interactive Plotly charts |
| `Recommendations/` | Cards showing AI-generated tire compound and pit-lap suggestions |
| `Common/` | Shared UI primitives: Button, Modal, Loading spinner, ErrorBoundary |

**State management:** React Context (`AuthContext`, `AppContext`). No external state library.

**API communication:** Service modules in `frontend/src/services/` wrap `axios` calls to the backend.

---

### 2. Backend API Layer (FastAPI)

All routes live under `/api/v1/`. Each endpoint:
1. Receives the HTTP request
2. Validates the body/params with a **Pydantic schema**
3. Delegates to the matching **service**
4. Returns a typed JSON response

**Middleware:**
- `middleware/auth.py` — JWT / session authentication
- `middleware/error_handler.py` — consistent error response format

**Dependencies** (`api/v1/dependencies.py`): shared FastAPI `Depends` callables (DB session, current user, etc.)

---

### 3. Services Layer

Pure Python business logic. No direct HTTP or ORM imports — services receive data and return data.

| Service | Core responsibility |
|---------|-------------------|
| `LapTimeService` | Invokes ML predictor, validates feature ranges, formats confidence interval |
| `StrategyService` | Tire degradation math, pit-window calculation, strategy comparison |
| `RankingService` | Aggregates lap/race results, computes weighted performance scores |
| `TelemetryService` | Processes raw telemetry arrays, computes derived channels (delta, ERS) |
| `RecommendationService` | Combines outputs from multiple models into actionable suggestions |
| `DataSyncService` | Coordinates FastF1 fetches, transforms raw data, triggers DB upserts |

---

### 4. ML Pipeline

Located in `backend/app/ml/`.

```
Raw F1 data
    │
    ▼
preprocessing/data_cleaner.py     ← removes nulls, outliers
    │
    ▼
preprocessing/feature_engineer.py ← tire age, fuel load delta, track temp bins
    │
    ▼
preprocessing/scaler.py           ← StandardScaler / MinMaxScaler
    │
    ▼
models/lap_time_model.py          ← XGBoost Regressor
models/strategy_classifier.py     ← Scikit-learn Classifier
models/pit_optimization.py        ← Optimization model
    │
    ▼
inference/model_loader.py         ← loads .pkl artifacts at startup
inference/predictor.py            ← stateless predict() calls
```

**Training scripts** live in `ml_models/notebooks/` and `scripts/train_models.py`. Artifacts are persisted to `ml_models/trained_models/`.

---

### 5. Database (PostgreSQL)

Managed via **SQLAlchemy ORM**. Models in `backend/app/models/`:

| Model | Table | Description |
|-------|-------|-------------|
| `Session` | `sessions` | Race weekend sessions (FP1–3, Quali, Race) |
| `Driver` | `drivers` | Driver profiles and metadata |
| `Constructor` | `constructors` | Team / constructor info |
| `Lap` | `laps` | Per-lap timing, tire compound, fuel estimate |
| `Telemetry` | `telemetry` | High-frequency channel data (speed, throttle, brake, gear) |
| `PitStop` | `pit_stops` | Pit entry/exit timing and tire change data |
| `Simulation` | `simulations` | User-saved race scenario predictions |

Schema files in `database/schemas/`:
- `tables.sql` — DDL for all tables
- `indexes.sql` — covering indexes for common query patterns
- `views.sql` — pre-joined views for ranking and telemetry queries

---

### 6. Data Source (FastF1)

`DataSyncService` wraps the `fastf1` Python library. Sync runs:
- **On demand** via `scripts/fetch_data.py`
- **Scheduled** (daily/weekly) via a cron job or background task

Flow:
```
fastf1.get_session(year, round, 'R').load()
    → lap data, telemetry, weather, pit stops
    → transform to ORM model instances
    → Session.merge() into PostgreSQL
```

Data is cached locally at `data/cache/` to avoid redundant API calls.

---

## Request Lifecycle: Lap Time Prediction

```
1.  User fills LapTimeForm (driver, tire compound, lap number, fuel load, temp)
2.  Frontend validates fields locally
3.  POST /api/v1/lap-times  { driver_id, tire_compound, lap, fuel_kg, track_temp }
4.  FastAPI router → LapTimeEndpoint handler
5.  Pydantic LapTimeRequest schema validates & coerces types
6.  LapTimeService.predict(request) called
7.  FeatureEngineer.transform(request) → feature vector
8.  Scaler.transform(feature_vector) → normalized input
9.  XGBoostPredictor.predict(normalized_input) → (lap_time_seconds, confidence)
10. Service formats response: { predicted_time, confidence_interval, comparable_laps }
11. JSON response → Frontend
12. LapTimeChart renders prediction with historical reference lines
```

---

## Security Considerations

- All API inputs validated by Pydantic schemas before reaching service layer
- Auth middleware verifies JWT on protected routes
- Database queries use SQLAlchemy ORM (parameterized — no raw string interpolation)
- Production secrets loaded from environment variables only (never hardcoded)
- `config/.env.prod` is git-ignored

---

## Performance Considerations

- **ML model caching:** Models loaded once at startup via `model_loader.py`, held in memory
- **Response caching:** Repeated identical prediction requests cached via `utils/cache.py`
- **DB indexes:** Covering indexes on `(driver_id, session_id)`, `(lap_number, tire_compound)` for fast lookups
- **Async FastAPI:** I/O-bound endpoints (DB reads) use `async def` handlers
- **FastF1 cache:** Raw telemetry cached to disk to skip re-download on re-runs
