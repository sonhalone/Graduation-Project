# Task: SETUP_GUIDE.md — Step 2: Environment Variables

## Step 1 — Created `.env.example`
- Created `.env.example` at the project root
- Contains template values for `DATABASE_URL`, `SECRET_KEY`, `DEBUG`, `ENVIRONMENT`, and `FASTF1_CACHE_DIR`
- Why: Provides a safe, committed reference file that developers copy and fill in without ever committing real secrets

## Step 2 — Copied `.env.example` → `.env`
- Ran `cp .env.example .env` to produce the active local environment file
- Why: `.env` is what the application reads at runtime; it is git-ignored so secrets stay local

## Step 3 — Created `config/.env.dev`
- Created `config/.env.dev` with development-specific values (DEBUG=true, dev DB name, dev secret key)
- Also created the `config/` directory which did not exist
- Why: Per-stage env files allow the same codebase to run cleanly in dev, test, and prod

## Step 4 — Created `config/.env.test`
- Created `config/.env.test` with test-specific values (DEBUG=false, separate test DB `f1_strategy_test`)
- Why: CI pipelines should use an isolated test database to avoid polluting dev data

## Step 5 — Created `data/cache/` directory
- Created `data/cache/` which is the default `FASTF1_CACHE_DIR`
- Why: FastF1 requires the cache directory to exist before writing telemetry data to disk

## Step 6 — Created root `.gitignore`
- Created `.gitignore` at the project root
- Ignores: `.env`, `config/.env.prod`, `__pycache__`, `venv/`, `data/`, `*.pkl` artifacts, `frontend/node_modules/`, IDE files
- Why: No root `.gitignore` existed; without it secrets and large binary files would be committed accidentally

---

## How to Run Step 2

```bash
# 1. Copy the example env file to create your local .env
cp .env.example .env

# 2. Open .env and fill in your actual values
#    - DATABASE_URL  → your PostgreSQL connection string
#    - SECRET_KEY    → any long random string
#    - DEBUG / ENVIRONMENT → leave as-is for local dev

# 3. (Optional) verify the file was created
cat .env
```

**Stage-specific files** (already created, edit as needed):
```bash
config/.env.dev    # local development
config/.env.test   # CI / test runs
config/.env.prod   # production — create manually, never commit
```
