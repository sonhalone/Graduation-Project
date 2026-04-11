# Project Structure — F1-Strategy-Sim

Complete directory layout with the purpose of every folder and key file.

---

## Root Layout

```
F1-Strategy-Sim/
├── backend/          # Python FastAPI application
├── frontend/         # React web application
├── ml_models/        # ML artifacts and Jupyter notebooks
├── data/             # F1 data files (git-ignored)
├── database/         # SQL schemas, migrations, seed data
├── config/           # Environment and infrastructure config
├── docs/             # Project documentation (this folder)
├── scripts/          # One-off utility scripts
├── tests/            # Integration and end-to-end tests
├── .github/          # GitHub Actions CI/CD workflows
├── .env.example      # Example environment variables
├── requirements.txt  # Root Python dependencies
├── CLAUDE.md         # Claude Code context file
└── README.md         # Project introduction
```

---

## `backend/`

```
backend/
└── app/
    ├── main.py               # FastAPI app factory, middleware registration, router mounting
    ├── config.py             # Pydantic Settings — reads from .env
    │
    ├── api/
    │   └── v1/
    │       ├── endpoints/
    │       │   ├── lap_time.py          # POST /lap-times, GET /lap-times/history
    │       │   ├── strategy.py          # POST /strategies/simulate, GET /strategies/comparison
    │       │   ├── ranking.py           # GET /rankings/drivers, GET /rankings/constructors
    │       │   ├── telemetry.py         # GET /telemetry, GET /telemetry/compare
    │       │   └── recommendations.py  # GET /recommendations
    │       └── dependencies.py         # Shared FastAPI Depends (db session, auth user)
    │
    ├── services/
    │   ├── lap_time_service.py          # Prediction logic, feature preparation
    │   ├── strategy_service.py          # Tire deg math, pit window calculation
    │   ├── ranking_service.py           # Performance aggregation, scoring
    │   ├── recommendation_service.py    # Combines model outputs into suggestions
    │   ├── telemetry_service.py         # Telemetry processing and derived channels
    │   └── data_sync_service.py         # FastF1 fetch → DB upsert pipeline
    │
    ├── models/                          # SQLAlchemy ORM models (map to DB tables)
    │   ├── base.py
    │   ├── session.py
    │   ├── driver.py
    │   ├── constructor.py
    │   ├── telemetry.py
    │   ├── lap.py
    │   ├── pit_stop.py
    │   └── simulation.py
    │
    ├── ml/
    │   ├── models/
    │   │   ├── lap_time_model.py        # XGBoost regressor wrapper
    │   │   ├── strategy_classifier.py   # GBM classifier wrapper
    │   │   └── pit_optimization.py      # Scipy optimizer
    │   ├── preprocessing/
    │   │   ├── data_cleaner.py          # Invalid lap filtering, outlier removal
    │   │   ├── feature_engineer.py      # Derived features (tire_age_sq, pace_baseline)
    │   │   └── scaler.py               # StandardScaler fit/transform
    │   ├── training/
    │   │   ├── train_lap_model.py
    │   │   ├── train_strategy_model.py
    │   │   └── model_validator.py       # Cross-validation, per-circuit metrics
    │   └── inference/
    │       ├── predictor.py             # Stateless predict() interface
    │       └── model_loader.py          # Loads .pkl files at app startup
    │
    ├── schemas/                         # Pydantic request/response models
    │   ├── lap_time_schema.py
    │   ├── strategy_schema.py
    │   ├── ranking_schema.py
    │   ├── telemetry_schema.py
    │   └── recommendation_schema.py
    │
    ├── utils/
    │   ├── data_utils.py
    │   ├── math_utils.py
    │   ├── tire_utils.py                # Tire degradation calculations
    │   ├── cache.py                     # In-memory response caching
    │   └── logging.py                   # Centralized logger setup
    │
    ├── database/
    │   ├── connection.py                # SQLAlchemy engine and session factory
    │   └── migrations/                  # Alembic migration versions
    │
    └── middleware/
        ├── auth.py                      # JWT validation
        └── error_handler.py             # Consistent error response format
```

---

## `frontend/`

```
frontend/
├── public/
│   ├── index.html
│   └── favicon.ico
│
└── src/
    ├── index.js
    ├── App.js
    │
    ├── components/
    │   ├── Layout/
    │   │   ├── Header.js
    │   │   ├── Sidebar.js
    │   │   └── Footer.js
    │   ├── LapTimePredictor/
    │   │   ├── LapTimeForm.js           # Parameter input form
    │   │   ├── LapTimeChart.js          # Predicted vs historical chart
    │   │   └── LapTimeResults.js        # Result card with confidence interval
    │   ├── StrategySimulator/
    │   │   ├── StrategyForm.js          # Race + driver config form
    │   │   ├── StrategyTimeline.js      # Pit stop timeline visualization
    │   │   └── ComparisonChart.js       # One-stop vs two-stop delta chart
    │   ├── RankingSystem/
    │   │   ├── RankingTable.js          # Sortable leaderboard table
    │   │   ├── RankingFilters.js        # Season, circuit, metric filters
    │   │   └── DriverStats.js           # Detailed driver stat panel
    │   ├── TelemetryViewer/
    │   │   ├── TelemetryChart.js        # Speed/throttle/brake trace (Plotly)
    │   │   ├── TraceOverlay.js          # Two-driver overlay mode
    │   │   └── DataSelector.js          # Channel and lap selector
    │   ├── Recommendations/
    │   │   ├── RecommendationCard.js    # Single recommendation with confidence
    │   │   └── RecommendationsList.js   # List of all current recommendations
    │   └── Common/
    │       ├── Button.js
    │       ├── Modal.js
    │       ├── Loading.js
    │       └── ErrorBoundary.js
    │
    ├── pages/
    │   ├── Home.js
    │   ├── LapTimePrediction.js
    │   ├── StrategySimulation.js
    │   ├── Rankings.js
    │   ├── TelemetryAnalysis.js
    │   ├── Dashboard.js
    │   └── NotFound.js
    │
    ├── services/                        # Axios API client wrappers
    │   ├── api.js                       # Base axios instance with interceptors
    │   ├── lapTimeService.js
    │   ├── strategyService.js
    │   ├── rankingService.js
    │   ├── telemetryService.js
    │   └── recommendationService.js
    │
    ├── context/
    │   ├── AuthContext.js               # Authentication state
    │   └── AppContext.js                # Global app state (season, circuit selection)
    │
    ├── hooks/
    │   ├── useApi.js                    # Generic data fetching hook
    │   ├── useLocalStorage.js
    │   └── useTelemetryData.js          # Telemetry polling / websocket hook
    │
    ├── utils/
    │   ├── formatters.js                # Time, date, number formatters
    │   ├── validators.js                # Form validation functions
    │   ├── constants.js                 # Tire compounds, circuit list, etc.
    │   └── helpers.js
    │
    └── styles/
        ├── App.css
        ├── index.css
        └── variables.css                # CSS custom properties (theme colors)
```

---

## `ml_models/`

```
ml_models/
├── trained_models/
│   ├── lap_time_model.pkl          # Serialized XGBoost regressor
│   ├── strategy_classifier.pkl     # Serialized GBM classifier
│   └── pit_optimizer.pkl           # Serialized optimizer state
│
└── notebooks/
    ├── data_exploration.ipynb      # EDA, distributions, missing value analysis
    ├── feature_analysis.ipynb      # Correlation heatmaps, feature importance
    ├── model_training.ipynb        # Interactive training and hyperparameter search
    └── performance_analysis.ipynb  # Residual plots, per-circuit MAE breakdown
```

---

## `database/`

```
database/
├── migrations/
│   └── versions/                   # Alembic migration scripts
├── schemas/
│   ├── tables.sql                  # Core DDL: sessions, drivers, laps, telemetry, pit_stops, simulations
│   ├── indexes.sql                 # Performance indexes
│   └── views.sql                   # v_lap_summary, v_tire_degradation
└── seed_data.sql                   # Constructors, drivers, circuit reference data
```

---

## `scripts/`

```
scripts/
├── setup_db.py        # Creates DB, applies schema, loads seed data
├── fetch_data.py      # Downloads F1 data from FastF1 into PostgreSQL
├── train_models.py    # Full ML training pipeline: clean → feature eng → train → save
└── deploy.sh          # Build Docker images and push to registry
```

---

## `docs/`

```
docs/
├── PROJECT_STRUCTURE.md    # This file — directory layout and file purposes
├── ARCHITECTURE.md         # System design, component interactions, request lifecycle
├── API_REFERENCE.md        # All API endpoints with request/response examples
├── DATABASE_SCHEMA.md      # Table definitions, indexes, views
├── ML_MODELS.md            # Model specs, features, hyperparameters, training pipeline
├── SETUP_GUIDE.md          # Local development setup, step by step
└── DEPLOYMENT.md           # Production deployment, CI/CD, Docker, cloud setup
```

---

## `config/`

```
config/
├── .env.dev            # Development environment variables
├── .env.test           # Test/CI environment variables
├── .env.prod           # Production secrets (git-ignored)
├── docker-compose.yml  # Local full-stack Docker setup
└── nginx.conf          # Nginx reverse proxy configuration
```

---

## `.github/`

```
.github/
├── workflows/
│   ├── ci.yml          # Runs tests on every push/PR
│   └── cd.yml          # Builds and deploys on merge to main
└── ISSUE_TEMPLATE/     # Bug report and feature request templates
```
