# Task: SETUP_GUIDE.md — Step 3: PostgreSQL Database + Data Collection (2010–2025)

## Step 1 — Created database/schemas/tables.sql
- Created `database/schemas/tables.sql`
- Contains CREATE TABLE IF NOT EXISTS DDL for: constructors, drivers, sessions, laps, telemetry, pit_stops, simulations
- Matches the schema defined in docs/DATABASE_SCHEMA.md exactly
- Why: Defines the full relational schema required to store F1 race data

## Step 2 — Created database/schemas/indexes.sql
- Created `database/schemas/indexes.sql`
- Adds covering indexes on: laps(session_id, driver_id), telemetry(lap_id, distance_m), sessions(year, round_number), drivers(driver_code), pit_stops(session_id, driver_id)
- Uses CREATE INDEX IF NOT EXISTS for idempotency
- Why: Ensures fast query performance for ranking, telemetry chart, and ML training queries

## Step 3 — Created database/schemas/views.sql
- Created `database/schemas/views.sql`
- Defines three views: v_lap_summary (aggregated per-driver stats), v_tire_degradation (stint delta), v_pit_stop_summary (joined pit stop context)
- Uses CREATE OR REPLACE VIEW for idempotency
- Why: Pre-joins common query patterns used by ranking endpoints and the ML training pipeline

## Step 4 — Created database/seed_data.sql
- Created `database/seed_data.sql`
- Seeds 24 constructors (10 active 2025 + 14 historical teams from 2010 onward)
- Seeds ~55 drivers who raced in F1 from 2010–2025 with driver codes, nationalities, DOB
- Uses ON CONFLICT DO NOTHING for idempotency (safe to re-run)
- Why: Provides reference data so driver/constructor lookups resolve without requiring a full data sync first

## Step 5 — Created scripts/setup_db.py
- Created `scripts/setup_db.py`
- Reads DATABASE_URL from .env, creates the database if absent, applies all 4 SQL files in order (tables → indexes → views → seed_data)
- Uses psycopg2 + python-dotenv; handles errors with rollback
- Why: One-command reproducible database setup; can be re-run safely

## Step 6 — Created scripts/fetch_data.py (configured for 2010–2025)
- Created `scripts/fetch_data.py`
- Iterates every season 2010–2025, every round, for specified session types (default: Race)
- Upserts constructors, drivers, sessions, laps, pit stops; optionally inserts telemetry (--telemetry flag)
- Defaults: --start-year 2010 --end-year 2025 --session R (configurable via CLI or DATA_START_YEAR / DATA_END_YEAR env vars)
- Normalises tire compound names across the 15-year naming changes (HYPERSOFT → SOFT, etc.)
- Estimates fuel load with linear burn model (~105 kg / total_laps)
- Why: Automates ingestion of 15 seasons of race data into PostgreSQL via FastF1

## Step 8 — Added 4 new tables for standings and results data
- Added to `database/schemas/tables.sql`: `race_results`, `qualifying_results`, `driver_standings`, `constructor_standings`
- Added matching indexes to `database/schemas/indexes.sql`
- Why: Jolpica API provides race results and standings back to 2000; needed separate tables since FastF1 only covers 2018+

## Step 9 — Rewrote scripts/fetch_data.py — dual-source architecture
- **Source A (Jolpica API, 2000–2025)**: fetches race results, qualifying results, driver standings, constructor standings per round via `https://api.jolpi.ca/ergast/f1`
- **Source B (FastF1, 2018–2025)**: fetches lap timing, pit stops, telemetry (opt-in) from live timing API
- Added `requests==2.32.3` to `requirements.txt` for Jolpica HTTP calls
- `--source both|jolpica|fastf1` flag controls which source runs
- Why: FastF1 v3.x live timing API only supports 2018+; Jolpica (Ergast replacement) covers back to 2000 for results and standings

## Step 10 — Split DATA_START_YEAR into two env vars
- Replaced `DATA_START_YEAR` with `DATA_START_YEAR_STANDINGS=2000` and `DATA_START_YEAR_TELEMETRY=2018`
- Updated `.env`, `.env.example`, `config/.env.dev`
- Why: The two sources have different minimum supported years

## Step 7 — Added DATA_START_YEAR / DATA_END_YEAR to .env files
- Updated .env, .env.example, config/.env.dev to include DATA_START_YEAR=2010 and DATA_END_YEAR=2025
- Why: Allows the year range to be changed per environment without touching script code

## Step 12 — Cleaned up database IDs and added hard-reset support

- Modified `database/seed_data.sql`
  - Added `('Unknown', ...)` constructor as the first insert so it always gets a predictable low ID instead of a random high one mid-sync
  - Added `SELECT setval(...)` at the end to reset `constructors_id_seq` and `drivers_id_seq` to `MAX(id)` after seeding — prevents large ID gaps caused by ON CONFLICT consuming sequence values during upserts
- Created `database/schemas/reset.sql`
  - Drops all views and tables in reverse FK dependency order
  - Used by `setup_db.py --reset` for a clean rebuild
- Modified `scripts/setup_db.py`
  - Added `--reset` CLI flag: applies `reset.sql` before the normal schema + seed flow
  - Extracted `parse_args()` function
  - Why: gives a safe, one-command way to wipe and rebuild the database without touching PostgreSQL directly

## Step 11 — Fixed driver full_name and nationality being overwritten by bad data

- Modified `scripts/fetch_data.py`

### Bug 1 — full_name set to driver code (e.g. "VER" instead of "Max Verstappen")
- **Root cause (fallback path):** When a driver appears in lap data but not in `session.results`, the code called `upsert_driver(cur, drv_code, drv_code, ...)` — using the 3-letter code as the full name.
- **Root cause (upsert logic):** `ON CONFLICT DO UPDATE SET full_name = EXCLUDED.full_name` unconditionally overwrote the existing name, so correct seed-data names got replaced.
- **Fix:** Pass `None` as `full_name` in the fallback path. Updated `upsert_driver` to use `COALESCE(EXCLUDED.full_name, drivers.full_name)` so a NULL value never clobbers an existing good name. On a brand-new insert, falls back to the driver code as a placeholder.

### Bug 2 — nationality missing or wrong
- **Root cause:** FastF1's `session.results` provides `CountryCode` (a 2-letter ISO code like "NL"), not a nationality string like "Dutch". Storing it overwrote the correct nationality from seed data. Also `str(None)` produced the literal string `"none"`.
- **Fix:** Nationality is no longer read from FastF1 results. Pass `None` in the FastF1 path. Updated `upsert_driver` to use `COALESCE(EXCLUDED.nationality, drivers.nationality)` to preserve whatever nationality was already set by seed data or Jolpica.

---

## How to Run Step 3

### Prerequisites
```bash
# Ensure DATABASE_URL is set in .env (done in Step 2)
# Ensure Python dependencies are installed
pip install -r requirements.txt
```

### 3a — Create the database and apply schema
```bash
python scripts/setup_db.py
```
This will:
1. Create the `f1_strategy` database if it does not exist
2. Apply `database/schemas/tables.sql` — all 11 tables
3. Apply `database/schemas/indexes.sql` — performance indexes
4. Apply `database/schemas/views.sql` — query views
5. Load `database/seed_data.sql` — constructors, drivers reference data + sequence reset

### 3b — Verify tables were created
```bash
psql -U postgres -d f1_strategy -c "\dt"
```

### 3c — Re-run setup_db.py to apply new tables
```bash
# Safe to re-run — all DDL uses IF NOT EXISTS / CREATE OR REPLACE
python scripts/setup_db.py
```

### 3d — Full clean rebuild (drops all data)
```bash
# Drops all tables/views and rebuilds from scratch — erases all fetched data
python scripts/setup_db.py --reset
```

### 3d — Fetch all data
```bash
# Both sources: Jolpica (2000–2025) + FastF1 race sessions (2018–2025)
python scripts/fetch_data.py

# Jolpica only — standings + qualifying results (2000–2025, ~10–20 min)
python scripts/fetch_data.py --source jolpica

# FastF1 only — detailed lap timing (2018–2025, ~30–60 min)
python scripts/fetch_data.py --source fastf1

# FastF1 with telemetry (2018–2025, several hours, millions of rows)
python scripts/fetch_data.py --source fastf1 --telemetry

# Single season test run
python scripts/fetch_data.py --end-year 2024 --start-year-standings 2024 --start-year-telemetry 2024

# Single round
python scripts/fetch_data.py --round 1 --end-year 2024 --start-year-standings 2024 --start-year-telemetry 2024
```
