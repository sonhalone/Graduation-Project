# Database Schema — F1-Strategy-Sim

PostgreSQL database design for storing F1 race data, telemetry, and user simulations.

---

## Overview

```
sessions ──────────────────────────────────────────────────────────────┐
    │                                                                   │
    ├── laps ──────────── telemetry                                     │
    │       └── pit_stops                                               │
    │                                                                   │
    ├── race_results                                                    │
    ├── qualifying_results                                              │
    │                                                                   │
    ├── drivers ────────────────────────────────────────────────────┐   │
    └── constructors                                                │   │
                                                                    │   │
simulations ──────────────────────────────────────────(driver, session) │
driver_standings ──────────────────────────────────────────────────┘   │
constructor_standings ─────────────────────────────────────────────────┘
```

---

## Tables

### `sessions`

Stores each F1 race weekend session.

```sql
CREATE TABLE sessions (
    id              SERIAL PRIMARY KEY,
    year            INTEGER NOT NULL,
    round_number    INTEGER NOT NULL,
    circuit_id      VARCHAR(50) NOT NULL,
    circuit_name    VARCHAR(100) NOT NULL,
    session_type    VARCHAR(20) NOT NULL,   -- 'FP1','FP2','FP3','Q','R'
    session_date    DATE NOT NULL,
    total_laps      INTEGER,
    weather         JSONB,                  -- { "air_temp": 28, "track_temp": 42, ... }
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE (year, round_number, session_type)
);
```

---

### `drivers`

Driver profile and metadata.

```sql
CREATE TABLE drivers (
    id              SERIAL PRIMARY KEY,
    driver_code     VARCHAR(3) NOT NULL UNIQUE,  -- 'VER', 'HAM', 'LEC'
    full_name       VARCHAR(100) NOT NULL,
    nationality     VARCHAR(50),
    date_of_birth   DATE,
    constructor_id  INTEGER REFERENCES constructors(id),
    active          BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT NOW()
);
```

---

### `constructors`

Team / constructor information.

```sql
CREATE TABLE constructors (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(100) NOT NULL UNIQUE,  -- 'Red Bull Racing'
    short_name      VARCHAR(30),                   -- 'Red Bull'
    nationality     VARCHAR(50),
    active          BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT NOW()
);
```

---

### `laps`

Per-lap timing, tire, and fuel data for each driver in a session.

```sql
CREATE TABLE laps (
    id              SERIAL PRIMARY KEY,
    session_id      INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    driver_id       INTEGER NOT NULL REFERENCES drivers(id),
    lap_number      INTEGER NOT NULL,
    lap_time_s      FLOAT,                  -- NULL if lap not completed (pit, SC)
    sector_1_s      FLOAT,
    sector_2_s      FLOAT,
    sector_3_s      FLOAT,
    tire_compound   VARCHAR(10) NOT NULL,   -- 'SOFT','MEDIUM','HARD','INTER','WET'
    tire_age_laps   INTEGER NOT NULL DEFAULT 1,
    fuel_load_kg    FLOAT,                  -- estimated
    is_personal_best BOOLEAN DEFAULT FALSE,
    is_valid        BOOLEAN DEFAULT TRUE,   -- FALSE if track limits, yellow flag, etc.
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE (session_id, driver_id, lap_number)
);
```

---

### `telemetry`

High-frequency channel data sampled per lap (~10 Hz).

```sql
CREATE TABLE telemetry (
    id              BIGSERIAL PRIMARY KEY,
    lap_id          INTEGER NOT NULL REFERENCES laps(id) ON DELETE CASCADE,
    time_ms         INTEGER NOT NULL,       -- milliseconds from lap start
    distance_m      FLOAT NOT NULL,         -- meters from lap start
    speed_kmh       FLOAT,
    throttle_pct    FLOAT,                  -- 0–100
    brake           BOOLEAN,
    gear            SMALLINT,
    rpm             INTEGER,
    drs             BOOLEAN,
    x_pos           FLOAT,                  -- track position X
    y_pos           FLOAT,                  -- track position Y
    UNIQUE (lap_id, time_ms)
);
```

> Telemetry rows are bulk-inserted. Expect ~1,500–3,000 rows per lap.

---

### `pit_stops`

Pit stop timing and tire change records.

```sql
CREATE TABLE pit_stops (
    id              SERIAL PRIMARY KEY,
    session_id      INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    driver_id       INTEGER NOT NULL REFERENCES drivers(id),
    lap_number      INTEGER NOT NULL,
    pit_in_time_s   FLOAT,                  -- race time at pit entry
    pit_out_time_s  FLOAT,                  -- race time at pit exit
    stop_duration_s FLOAT,                  -- total stationary time
    compound_in     VARCHAR(10),            -- tire removed
    compound_out    VARCHAR(10),            -- tire fitted
    created_at      TIMESTAMP DEFAULT NOW()
);
```

---

### `race_results`

Finishing position, points, and status per driver per race session.
Populated from Jolpica API (2000+) and FastF1 results (2018+).

```sql
CREATE TABLE IF NOT EXISTS race_results (
    id                 SERIAL PRIMARY KEY,
    session_id         INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    driver_id          INTEGER NOT NULL REFERENCES drivers(id),
    constructor_id     INTEGER REFERENCES constructors(id),
    position           SMALLINT,               -- NULL if DNF/DSQ
    grid_position      SMALLINT,
    points             FLOAT NOT NULL DEFAULT 0,
    laps_completed     SMALLINT,
    status             VARCHAR(50),            -- 'Finished', '+1 Lap', 'Engine', etc.
    fastest_lap        BOOLEAN DEFAULT FALSE,
    fastest_lap_time_s FLOAT,
    created_at         TIMESTAMP DEFAULT NOW(),
    UNIQUE (session_id, driver_id)
);
```

---

### `qualifying_results`

Q1/Q2/Q3 best times and final grid position per driver.
Populated from Jolpica API (2000+) and FastF1 (2018+).

```sql
CREATE TABLE IF NOT EXISTS qualifying_results (
    id             SERIAL PRIMARY KEY,
    session_id     INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    driver_id      INTEGER NOT NULL REFERENCES drivers(id),
    constructor_id INTEGER REFERENCES constructors(id),
    position       SMALLINT,                   -- final qualifying position
    q1_time_s      FLOAT,
    q2_time_s      FLOAT,
    q3_time_s      FLOAT,
    created_at     TIMESTAMP DEFAULT NOW(),
    UNIQUE (session_id, driver_id)
);
```

---

### `driver_standings`

Championship standings snapshot per driver after each round.
Populated from Jolpica API (2000+).

```sql
CREATE TABLE IF NOT EXISTS driver_standings (
    id           SERIAL PRIMARY KEY,
    year         INTEGER NOT NULL,
    round_number INTEGER NOT NULL,
    driver_id    INTEGER NOT NULL REFERENCES drivers(id),
    position     SMALLINT NOT NULL,
    points       FLOAT NOT NULL,
    wins         SMALLINT NOT NULL DEFAULT 0,
    created_at   TIMESTAMP DEFAULT NOW(),
    UNIQUE (year, round_number, driver_id)
);
```

---

### `constructor_standings`

Championship standings snapshot per constructor after each round.
Populated from Jolpica API (2000+).

```sql
CREATE TABLE IF NOT EXISTS constructor_standings (
    id             SERIAL PRIMARY KEY,
    year           INTEGER NOT NULL,
    round_number   INTEGER NOT NULL,
    constructor_id INTEGER NOT NULL REFERENCES constructors(id),
    position       SMALLINT NOT NULL,
    points         FLOAT NOT NULL,
    wins           SMALLINT NOT NULL DEFAULT 0,
    created_at     TIMESTAMP DEFAULT NOW(),
    UNIQUE (year, round_number, constructor_id)
);
```

---

### `simulations`

User-saved race strategy predictions.

```sql
CREATE TABLE simulations (
    id              SERIAL PRIMARY KEY,
    user_id         VARCHAR(100),           -- optional: auth user reference
    session_id      INTEGER REFERENCES sessions(id),
    driver_id       INTEGER REFERENCES drivers(id),
    strategy_type   VARCHAR(20) NOT NULL,   -- 'ONE_STOP','TWO_STOP','THREE_STOP'
    parameters      JSONB NOT NULL,         -- full input snapshot
    result          JSONB NOT NULL,         -- full prediction output snapshot
    created_at      TIMESTAMP DEFAULT NOW()
);
```

---

## Indexes

```sql
-- Laps: fast lookups by driver and session
CREATE INDEX idx_laps_session_driver ON laps (session_id, driver_id);
CREATE INDEX idx_laps_compound       ON laps (tire_compound);
CREATE INDEX idx_laps_valid          ON laps (is_valid) WHERE is_valid = TRUE;

-- Telemetry: bulk reads and ordered distance access
CREATE INDEX idx_telemetry_lap      ON telemetry (lap_id);
CREATE INDEX idx_telemetry_distance ON telemetry (lap_id, distance_m);

-- Pit stops
CREATE INDEX idx_pit_stops_session_driver ON pit_stops (session_id, driver_id);

-- Sessions: year/round and circuit lookups
CREATE INDEX idx_sessions_year    ON sessions (year, round_number);
CREATE INDEX idx_sessions_circuit ON sessions (circuit_id);
CREATE INDEX idx_sessions_type    ON sessions (session_type);

-- Drivers: 3-letter code (FastF1 primary identifier)
CREATE UNIQUE INDEX idx_drivers_code     ON drivers (driver_code);
CREATE UNIQUE INDEX idx_constructors_name ON constructors (name);

-- Race results
CREATE INDEX idx_race_results_session ON race_results (session_id);
CREATE INDEX idx_race_results_driver  ON race_results (driver_id);
CREATE INDEX idx_race_results_points  ON race_results (session_id, points DESC);

-- Qualifying results
CREATE INDEX idx_qual_results_session ON qualifying_results (session_id);
CREATE INDEX idx_qual_results_driver  ON qualifying_results (driver_id);

-- Driver standings
CREATE INDEX idx_driver_standings_year   ON driver_standings (year, round_number);
CREATE INDEX idx_driver_standings_driver ON driver_standings (driver_id);

-- Constructor standings
CREATE INDEX idx_ctor_standings_year ON constructor_standings (year, round_number);
CREATE INDEX idx_ctor_standings_ctor ON constructor_standings (constructor_id);
```

---

## Views

### `v_lap_summary`

Aggregated lap statistics per driver per session — used by ranking endpoints and leaderboard queries.

```sql
CREATE OR REPLACE VIEW v_lap_summary AS
SELECT
    s.year,
    s.round_number,
    s.circuit_name,
    s.session_type,
    d.driver_code,
    d.full_name,
    c.name                 AS constructor,
    COUNT(l.id)            AS total_laps,
    MIN(l.lap_time_s)      AS best_lap_s,
    AVG(l.lap_time_s)      AS avg_lap_s,
    STDDEV(l.lap_time_s)   AS consistency_stddev,
    MIN(l.sector_1_s)      AS best_s1,
    MIN(l.sector_2_s)      AS best_s2,
    MIN(l.sector_3_s)      AS best_s3
FROM laps l
JOIN sessions      s ON s.id = l.session_id
JOIN drivers       d ON d.id = l.driver_id
LEFT JOIN constructors c ON c.id = d.constructor_id
WHERE l.is_valid = TRUE AND l.lap_time_s IS NOT NULL
GROUP BY s.year, s.round_number, s.circuit_name, s.session_type,
         d.driver_code, d.full_name, c.name;
```

---

### `v_tire_degradation`

Tire performance delta across laps within a stint — used by the ML training pipeline and StrategyService.

```sql
CREATE OR REPLACE VIEW v_tire_degradation AS
SELECT
    l.session_id,
    l.driver_id,
    d.driver_code,
    l.tire_compound,
    l.tire_age_laps,
    l.lap_time_s,
    l.lap_time_s - MIN(l.lap_time_s) OVER (
        PARTITION BY l.session_id, l.driver_id, l.tire_compound
    )                      AS deg_delta_s,
    s.year,
    s.circuit_id
FROM laps l
JOIN sessions s ON s.id = l.session_id
JOIN drivers  d ON d.id = l.driver_id
WHERE l.is_valid = TRUE AND l.lap_time_s IS NOT NULL;
```

---

### `v_pit_stop_summary`

Joined pit stop view with driver and session context — used by strategy simulation and recommendations.

```sql
CREATE OR REPLACE VIEW v_pit_stop_summary AS
SELECT
    p.id,
    s.year,
    s.circuit_name,
    d.driver_code,
    d.full_name,
    p.lap_number,
    p.stop_duration_s,
    p.compound_in,
    p.compound_out,
    p.pit_in_time_s,
    p.pit_out_time_s
FROM pit_stops p
JOIN sessions s ON s.id = p.session_id
JOIN drivers  d ON d.id = p.driver_id;
```

---

## Seed Data

`database/seed_data.sql` loads:
- All current F1 constructors
- All active drivers with `driver_code` mappings
- Reference circuit list with `circuit_id` slugs

Run via:
```bash
psql -U postgres -d f1_strategy -f database/seed_data.sql
```

---

## Migrations (Alembic)

Migration files live in `backend/app/database/migrations/versions/`.

```bash
# Apply all pending migrations
alembic upgrade head

# Create a new migration after changing a model
alembic revision --autogenerate -m "add weather column to sessions"

# Roll back one migration
alembic downgrade -1
```
