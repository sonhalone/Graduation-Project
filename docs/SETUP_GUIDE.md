# Setup Guide — F1-Strategy-Sim

Step-by-step instructions to get the full stack running locally for development.

---

## Prerequisites

| Tool | Minimum Version | Check |
|------|----------------|-------|
| Python | 3.9+ | `python --version` |
| Node.js | 16+ | `node --version` |
| npm | 8+ | `npm --version` |
| PostgreSQL | 13+ | `psql --version` |
| Git | any | `git --version` |
| Docker (optional) | 20+ | `docker --version` |

---

## Step 1 — Clone the Repository

```bash
git clone https://github.com/<your-org>/F1-Strategy-Sim.git
cd F1-Strategy-Sim
```

---

## Step 2 — Environment Variables

Copy the example env file and fill in the required values:

```bash
cp .env.example .env
```

Open `.env` and set:

```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/f1_strategy

# App
SECRET_KEY=your-secret-key-here
DEBUG=true
ENVIRONMENT=development

# FastF1 cache directory
FASTF1_CACHE_DIR=./data/cache
```

Environment files per stage live in `config/`:
- `config/.env.dev` — local development
- `config/.env.test` — CI / test runs
- `config/.env.prod` — production (git-ignored, never commit)

---

## Step 3 — PostgreSQL Database

### 3a. Create the database

```bash
psql -U postgres -c "CREATE DATABASE f1_strategy;"
```

### 3b. Run the schema setup script

```bash
python scripts/setup_db.py
```

This will:
1. Apply `database/schemas/tables.sql` — core table definitions
2. Apply `database/schemas/indexes.sql` — performance indexes
3. Apply `database/schemas/views.sql` — query views
4. Load `database/seed_data.sql` — initial reference data

### 3c. Verify tables were created

```bash
psql -U postgres -d f1_strategy -c "\dt"
```

---

## Step 4 — Python Backend

### 4a. Install dependencies

```bash
pip install -r requirements.txt
```

Key packages installed:
- `fastapi`, `uvicorn` — API server
- `sqlalchemy`, `psycopg2-binary` — database ORM / driver
- `pydantic` — request/response validation
- `fastf1` — F1 telemetry data
- `pandas`, `numpy` — data processing
- `scikit-learn`, `xgboost` — ML models
- `pytest` — testing

### 4b. Run database migrations (Alembic)

```bash
alembic upgrade head
```

### 4c. Start the backend server

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at `http://localhost:8000`
Interactive docs at `http://localhost:8000/docs`

---

## Step 5 — Fetch F1 Data

Download historical F1 data from the FastF1 library into the local database:

```bash
python scripts/fetch_data.py
```

> This may take several minutes on first run. Data is cached to `data/cache/` to avoid re-downloading.

---

## Step 6 — Train ML Models

Train the lap time predictor, strategy classifier, and pit optimizer:

```bash
python scripts/train_models.py
```

Serialized model artifacts are saved to:
- `ml_models/trained_models/lap_time_model.pkl`
- `ml_models/trained_models/strategy_classifier.pkl`
- `ml_models/trained_models/pit_optimizer.pkl`

> Pre-trained models may already exist in the repo. Re-training is only required when new data is fetched or features change.

---

## Step 7 — React Frontend

### 7a. Install dependencies

```bash
cd frontend
npm install
```

### 7b. Configure frontend environment

```bash
cp .env.example .env
```

Set the backend URL:

```env
REACT_APP_API_URL=http://localhost:8000/api/v1
```

### 7c. Start the development server

```bash
npm start
```

Frontend will open at `http://localhost:3000`

---

## Step 8 — Verify Everything Works

| Service | URL | Expected |
|---------|-----|---------|
| Backend API | `http://localhost:8000/docs` | Swagger UI |
| Frontend | `http://localhost:3000` | React app loads |
| Health check | `http://localhost:8000/health` | `{"status": "ok"}` |

---

## Optional — Docker Compose

To run the full stack with Docker instead of installing services manually:

```bash
docker compose -f config/docker-compose.yml up --build
```

Services started:
- `db` — PostgreSQL on port 5432
- `backend` — FastAPI on port 8000
- `frontend` — React on port 3000

---

## Common Issues

| Problem | Fix |
|---------|-----|
| `psycopg2` install fails | Install `libpq-dev` (Linux) or `postgresql` (macOS via brew) |
| Port 8000 in use | Change port: `uvicorn ... --port 8001` |
| FastF1 data fetch timeout | Increase timeout or run with `--year 2023` flag to limit scope |
| Model file not found | Run `python scripts/train_models.py` first |
| React can't reach API | Confirm `REACT_APP_API_URL` matches backend port |
