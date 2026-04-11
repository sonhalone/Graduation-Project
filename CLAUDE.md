# CLAUDE.md — F1-Strategy-Sim

## Project Overview

**F1-Strategy-Sim** is a full-stack graduation project: a web-based system for lap time prediction and race strategy simulation in Formula One using real telemetry data.

- **Data source:** FastF1 library (real F1 telemetry/timing)
- **Backend:** Python 3.9+ / FastAPI / PostgreSQL / SQLAlchemy
- **ML pipeline:** Pandas, NumPy, Scikit-learn, XGBoost
- **Frontend:** React / Plotly / Matplotlib
- **Testing:** Pytest (backend)

---

## Repository Layout

```
F1-Strategy-Sim/
├── backend/app/
│   ├── main.py                  # FastAPI entry point
│   ├── config.py                # Env vars / settings
│   ├── api/v1/endpoints/        # Route handlers (lap_time, strategy, ranking, telemetry, recommendations)
│   ├── services/                # Business logic (one service per domain)
│   ├── models/                  # SQLAlchemy ORM models
│   ├── schemas/                 # Pydantic request/response schemas
│   ├── ml/                      # ML models, preprocessing, training, inference
│   ├── utils/                   # Shared helpers (tire utils, cache, logging)
│   └── database/                # DB connection pool, Alembic migrations
├── frontend/src/
│   ├── components/              # Feature-scoped React components
│   ├── pages/                   # Page-level components
│   ├── services/                # API client wrappers
│   ├── context/                 # React Context (Auth, App state)
│   └── hooks/                   # Custom React hooks
├── ml_models/
│   ├── trained_models/          # Serialized .pkl model artifacts
│   └── notebooks/               # Jupyter exploration notebooks
├── data/                        # Raw / processed / cached F1 data (git-ignored)
├── database/                    # SQL schemas, indexes, views, seed data
├── scripts/                     # setup_db.py, train_models.py, fetch_data.py
├── tests/                       # Integration & e2e tests
└── docs/                        # Architecture, API reference, DB schema, guides
```

---

## API Endpoints (v1)

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/v1/lap-times` | Predict lap time |
| POST | `/api/v1/strategies/simulate` | Simulate race strategy |
| GET | `/api/v1/rankings` | Driver / constructor rankings |
| GET | `/api/v1/telemetry` | Telemetry data & analysis |
| GET | `/api/v1/recommendations` | AI-powered pit/tire recommendations |

---

## Core Data Flows

**Lap Time Prediction:** User input → Pydantic validation → Lap Time Service → Feature engineering → XGBoost inference → JSON response → React chart

**Strategy Simulation:** User params → Strategy Service → DB historical data → Tire degradation model → Pit window calculation → One-stop vs two-stop comparison → React timeline

**Data Sync:** Scheduled job → FastF1 fetch → Transform/validate → PostgreSQL upsert → (optional) model retrain

---

## ML Models

| Model | Algorithm | Output |
|-------|-----------|--------|
| `lap_time_model.pkl` | XGBoost Regressor | Predicted lap time + confidence |
| `strategy_classifier.pkl` | Classification (Scikit-learn) | Recommended strategy type |
| `pit_optimizer.pkl` | Optimization model | Optimal pit lap windows |

**Features used:** tire age, tire compound, fuel load, track temperature, driver historical pace, circuit characteristics.

---

## Development Guidelines

### Adding a new feature
1. DB model → `backend/app/models/`
2. Service logic → `backend/app/services/`
3. API endpoint → `backend/app/api/v1/endpoints/`
4. Pydantic schema → `backend/app/schemas/`
5. React component → `frontend/src/components/`
6. Frontend API client → `frontend/src/services/`
7. Tests for backend and frontend
8. Update `docs/`

### Adding / updating an ML model
1. Explore in `ml_models/notebooks/`
2. Train and validate
3. Save artifact to `ml_models/trained_models/`
4. Add inference wrapper in `backend/app/ml/inference/`
5. Wire into the relevant service

---

## Environment & Setup

- Copy `.env.example` to `.env` and fill in values (DB URL, secrets, etc.)
- Environment files per stage: `config/.env.dev`, `config/.env.test`, `config/.env.prod`
- `config/.env.prod` is git-ignored — never commit it
- Docker Compose for local dev: `config/docker-compose.yml`

### Quick start (local)
```bash
# Backend
pip install -r requirements.txt
python scripts/setup_db.py
uvicorn backend.app.main:app --reload

# Frontend
cd frontend && npm install && npm start

# Fetch F1 data
python scripts/fetch_data.py

# Train models
python scripts/train_models.py
```

---

## Requirements

### Step Description Log

After completing **each step** of any task (feature addition, ML model update, bug fix, etc.), Claude must write a brief description of what was done and how to run it into a file inside the `describe/` folder at the project root.

**Rules:**
- One file per task/session, named descriptively (e.g., `describe/add_lap_time_endpoint.md`)
- Each completed step is appended as a numbered entry in that file
- The description must include: what was done, which files were created or modified, and why
- The `describe/` folder must exist at the project root; create it if it does not exist

**Example entry format:**
```
## Step 1 — Created DB model
- Created `backend/app/models/lap.py`
- Defines the `Lap` ORM model with columns: lap_number, tire_compound, fuel_estimate, session_id
- Why: Required to persist per-lap timing data fetched from FastF1

## Step 2 — Added service logic
- Created `backend/app/services/lap_time_service.py`
- Implements `predict()` method that calls the ML predictor and formats the confidence interval
- Why: Isolates business logic from the API layer
```

---

## Tech Stack Summary

| Layer | Technology |
|-------|-----------|
| Backend API | Python 3.9+, FastAPI |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Database | PostgreSQL |
| Data processing | Pandas, NumPy |
| ML | Scikit-learn, XGBoost |
| F1 data | FastF1 library |
| Frontend | React |
| Visualization | Plotly, Matplotlib |
| Testing | Pytest |
| CI/CD | GitHub Actions |
| Containers | Docker |
