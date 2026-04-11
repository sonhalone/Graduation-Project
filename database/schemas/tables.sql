-- =============================================================
-- F1-Strategy-Sim — Core Table Definitions
-- Apply with: psql -U postgres -d f1_strategy -f database/schemas/tables.sql
-- =============================================================

-- ---- Constructors -------------------------------------------
CREATE TABLE IF NOT EXISTS constructors (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(100) NOT NULL UNIQUE,   -- 'Red Bull Racing'
    short_name      VARCHAR(30),                    -- 'Red Bull'
    nationality     VARCHAR(50),
    active          BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- ---- Drivers ------------------------------------------------
CREATE TABLE IF NOT EXISTS drivers (
    id              SERIAL PRIMARY KEY,
    driver_code     VARCHAR(3) NOT NULL UNIQUE,     -- 'VER', 'HAM', 'LEC'
    full_name       VARCHAR(100) NOT NULL,
    nationality     VARCHAR(50),
    date_of_birth   DATE,
    constructor_id  INTEGER REFERENCES constructors(id),
    active          BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- ---- Sessions -----------------------------------------------
CREATE TABLE IF NOT EXISTS sessions (
    id              SERIAL PRIMARY KEY,
    year            INTEGER NOT NULL,
    round_number    INTEGER NOT NULL,
    circuit_id      VARCHAR(50) NOT NULL,
    circuit_name    VARCHAR(100) NOT NULL,
    session_type    VARCHAR(20) NOT NULL,            -- 'FP1','FP2','FP3','Q','R'
    session_date    DATE NOT NULL,
    total_laps      INTEGER,
    weather         JSONB,                           -- { "air_temp": 28, "track_temp": 42, ... }
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE (year, round_number, session_type)
);

-- ---- Laps ---------------------------------------------------
CREATE TABLE IF NOT EXISTS laps (
    id               SERIAL PRIMARY KEY,
    session_id       INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    driver_id        INTEGER NOT NULL REFERENCES drivers(id),
    lap_number       INTEGER NOT NULL,
    lap_time_s       FLOAT,                          -- NULL if lap not completed (pit, SC)
    sector_1_s       FLOAT,
    sector_2_s       FLOAT,
    sector_3_s       FLOAT,
    tire_compound    VARCHAR(10) NOT NULL,           -- 'SOFT','MEDIUM','HARD','INTER','WET'
    tire_age_laps    INTEGER NOT NULL DEFAULT 1,
    fuel_load_kg     FLOAT,                          -- estimated
    is_personal_best BOOLEAN DEFAULT FALSE,
    is_valid         BOOLEAN DEFAULT TRUE,           -- FALSE if track limits, yellow flag, etc.
    created_at       TIMESTAMP DEFAULT NOW(),
    UNIQUE (session_id, driver_id, lap_number)
);

-- ---- Telemetry ----------------------------------------------
-- High-frequency channel data sampled per lap (~10 Hz).
-- Expect ~1,500–3,000 rows per lap.
CREATE TABLE IF NOT EXISTS telemetry (
    id              BIGSERIAL PRIMARY KEY,
    lap_id          INTEGER NOT NULL REFERENCES laps(id) ON DELETE CASCADE,
    time_ms         INTEGER NOT NULL,               -- milliseconds from lap start
    distance_m      FLOAT NOT NULL,                 -- meters from lap start
    speed_kmh       FLOAT,
    throttle_pct    FLOAT,                          -- 0–100
    brake           BOOLEAN,
    gear            SMALLINT,
    rpm             INTEGER,
    drs             BOOLEAN,
    x_pos           FLOAT,                          -- track position X
    y_pos           FLOAT,                          -- track position Y
    UNIQUE (lap_id, time_ms)
);

-- ---- Pit Stops ----------------------------------------------
CREATE TABLE IF NOT EXISTS pit_stops (
    id              SERIAL PRIMARY KEY,
    session_id      INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    driver_id       INTEGER NOT NULL REFERENCES drivers(id),
    lap_number      INTEGER NOT NULL,
    pit_in_time_s   FLOAT,                          -- race time at pit entry
    pit_out_time_s  FLOAT,                          -- race time at pit exit
    stop_duration_s FLOAT,                          -- total stationary time
    compound_in     VARCHAR(10),                    -- tire removed
    compound_out    VARCHAR(10),                    -- tire fitted
    created_at      TIMESTAMP DEFAULT NOW()
);

-- ---- Race Results ------------------------------------------
-- Finishing position, points, status per driver per race.
-- Populated from Jolpica API (2000+) and FastF1 results (2018+).
CREATE TABLE IF NOT EXISTS race_results (
    id              SERIAL PRIMARY KEY,
    session_id      INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    driver_id       INTEGER NOT NULL REFERENCES drivers(id),
    constructor_id  INTEGER REFERENCES constructors(id),
    position        SMALLINT,                       -- NULL if DNF/DSQ
    grid_position   SMALLINT,
    points          FLOAT NOT NULL DEFAULT 0,
    laps_completed  SMALLINT,
    status          VARCHAR(50),                    -- 'Finished', '+1 Lap', 'Engine', etc.
    fastest_lap     BOOLEAN DEFAULT FALSE,
    fastest_lap_time_s FLOAT,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE (session_id, driver_id)
);

-- ---- Qualifying Results -------------------------------------
-- Q1/Q2/Q3 best times and final grid position per driver.
-- Populated from Jolpica API (2000+) and FastF1 (2018+).
CREATE TABLE IF NOT EXISTS qualifying_results (
    id              SERIAL PRIMARY KEY,
    session_id      INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    driver_id       INTEGER NOT NULL REFERENCES drivers(id),
    constructor_id  INTEGER REFERENCES constructors(id),
    position        SMALLINT,                       -- final qualifying position
    q1_time_s       FLOAT,
    q2_time_s       FLOAT,
    q3_time_s       FLOAT,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE (session_id, driver_id)
);

-- ---- Driver Championship Standings --------------------------
-- Standings snapshot after each round.
-- Populated from Jolpica API (2000+).
CREATE TABLE IF NOT EXISTS driver_standings (
    id              SERIAL PRIMARY KEY,
    year            INTEGER NOT NULL,
    round_number    INTEGER NOT NULL,
    driver_id       INTEGER NOT NULL REFERENCES drivers(id),
    position        SMALLINT NOT NULL,
    points          FLOAT NOT NULL,
    wins            SMALLINT NOT NULL DEFAULT 0,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE (year, round_number, driver_id)
);

-- ---- Constructor Championship Standings ---------------------
-- Standings snapshot after each round.
-- Populated from Jolpica API (2000+).
CREATE TABLE IF NOT EXISTS constructor_standings (
    id              SERIAL PRIMARY KEY,
    year            INTEGER NOT NULL,
    round_number    INTEGER NOT NULL,
    constructor_id  INTEGER NOT NULL REFERENCES constructors(id),
    position        SMALLINT NOT NULL,
    points          FLOAT NOT NULL,
    wins            SMALLINT NOT NULL DEFAULT 0,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE (year, round_number, constructor_id)
);

-- ---- Simulations --------------------------------------------
CREATE TABLE IF NOT EXISTS simulations (
    id              SERIAL PRIMARY KEY,
    user_id         VARCHAR(100),                   -- optional: auth user reference
    session_id      INTEGER REFERENCES sessions(id),
    driver_id       INTEGER REFERENCES drivers(id),
    strategy_type   VARCHAR(20) NOT NULL,           -- 'ONE_STOP','TWO_STOP','THREE_STOP'
    parameters      JSONB NOT NULL,                 -- full input snapshot
    result          JSONB NOT NULL,                 -- full prediction output snapshot
    created_at      TIMESTAMP DEFAULT NOW()
);
