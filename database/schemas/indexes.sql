-- =============================================================
-- F1-Strategy-Sim — Performance Indexes
-- Apply with: psql -U postgres -d f1_strategy -f database/schemas/indexes.sql
-- =============================================================

-- ---- Laps ---------------------------------------------------
-- Fast lap lookups by driver and session (ranking queries, ML training)
CREATE INDEX IF NOT EXISTS idx_laps_session_driver  ON laps (session_id, driver_id);
CREATE INDEX IF NOT EXISTS idx_laps_compound        ON laps (tire_compound);
CREATE INDEX IF NOT EXISTS idx_laps_valid           ON laps (is_valid) WHERE is_valid = TRUE;

-- ---- Telemetry ----------------------------------------------
-- Bulk reads by lap (chart rendering)
CREATE INDEX IF NOT EXISTS idx_telemetry_lap        ON telemetry (lap_id);
-- Ordered distance access (trace overlay)
CREATE INDEX IF NOT EXISTS idx_telemetry_distance   ON telemetry (lap_id, distance_m);

-- ---- Pit Stops ----------------------------------------------
CREATE INDEX IF NOT EXISTS idx_pit_stops_session_driver ON pit_stops (session_id, driver_id);

-- ---- Sessions -----------------------------------------------
-- Year + round lookups (data sync checks, ranking filters)
CREATE INDEX IF NOT EXISTS idx_sessions_year        ON sessions (year, round_number);
CREATE INDEX IF NOT EXISTS idx_sessions_circuit     ON sessions (circuit_id);
CREATE INDEX IF NOT EXISTS idx_sessions_type        ON sessions (session_type);

-- ---- Drivers ------------------------------------------------
-- 3-letter code lookup (FastF1 uses codes as primary identifiers)
CREATE UNIQUE INDEX IF NOT EXISTS idx_drivers_code  ON drivers (driver_code);

-- ---- Constructors -------------------------------------------
CREATE UNIQUE INDEX IF NOT EXISTS idx_constructors_name ON constructors (name);

-- ---- Race Results -------------------------------------------
CREATE INDEX IF NOT EXISTS idx_race_results_session     ON race_results (session_id);
CREATE INDEX IF NOT EXISTS idx_race_results_driver      ON race_results (driver_id);
CREATE INDEX IF NOT EXISTS idx_race_results_points      ON race_results (session_id, points DESC);

-- ---- Qualifying Results -------------------------------------
CREATE INDEX IF NOT EXISTS idx_qual_results_session     ON qualifying_results (session_id);
CREATE INDEX IF NOT EXISTS idx_qual_results_driver      ON qualifying_results (driver_id);

-- ---- Driver Standings ---------------------------------------
CREATE INDEX IF NOT EXISTS idx_driver_standings_year    ON driver_standings (year, round_number);
CREATE INDEX IF NOT EXISTS idx_driver_standings_driver  ON driver_standings (driver_id);

-- ---- Constructor Standings ----------------------------------
CREATE INDEX IF NOT EXISTS idx_ctor_standings_year      ON constructor_standings (year, round_number);
CREATE INDEX IF NOT EXISTS idx_ctor_standings_ctor      ON constructor_standings (constructor_id);
