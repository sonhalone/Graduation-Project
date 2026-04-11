-- =============================================================
-- F1-Strategy-Sim — Query Views
-- Apply with: psql -U postgres -d f1_strategy -f database/schemas/views.sql
-- =============================================================

-- ---- v_lap_summary ------------------------------------------
-- Aggregated lap statistics per driver per session.
-- Used by: ranking endpoints, leaderboard queries.
CREATE OR REPLACE VIEW v_lap_summary AS
SELECT
    s.year,
    s.round_number,
    s.circuit_name,
    s.session_type,
    d.driver_code,
    d.full_name,
    c.name                      AS constructor,
    COUNT(l.id)                 AS total_laps,
    MIN(l.lap_time_s)           AS best_lap_s,
    AVG(l.lap_time_s)           AS avg_lap_s,
    STDDEV(l.lap_time_s)        AS consistency_stddev,
    MIN(l.sector_1_s)           AS best_s1,
    MIN(l.sector_2_s)           AS best_s2,
    MIN(l.sector_3_s)           AS best_s3
FROM laps l
JOIN sessions     s ON s.id = l.session_id
JOIN drivers      d ON d.id = l.driver_id
LEFT JOIN constructors c ON c.id = d.constructor_id
WHERE l.is_valid = TRUE
  AND l.lap_time_s IS NOT NULL
GROUP BY
    s.year, s.round_number, s.circuit_name, s.session_type,
    d.driver_code, d.full_name, c.name;

-- ---- v_tire_degradation -------------------------------------
-- Tire performance delta across laps within a stint.
-- Used by: ML training pipeline, StrategyService, pit optimizer.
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
    )                           AS deg_delta_s,
    s.year,
    s.circuit_id
FROM laps l
JOIN sessions s ON s.id = l.session_id
JOIN drivers  d ON d.id = l.driver_id
WHERE l.is_valid = TRUE
  AND l.lap_time_s IS NOT NULL;

-- ---- v_pit_stop_summary -------------------------------------
-- Joined pit stop view with driver and session context.
-- Used by: strategy simulation, recommendations.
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
