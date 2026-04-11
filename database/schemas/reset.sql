-- =============================================================
-- F1-Strategy-Sim — Hard Reset (drops everything)
-- Used by setup_db.py --reset before re-applying the full schema.
-- Tables are dropped in reverse FK dependency order.
-- =============================================================

DROP VIEW  IF EXISTS v_pit_stop_summary   CASCADE;
DROP VIEW  IF EXISTS v_tire_degradation   CASCADE;
DROP VIEW  IF EXISTS v_lap_summary        CASCADE;

DROP TABLE IF EXISTS simulations          CASCADE;
DROP TABLE IF EXISTS constructor_standings CASCADE;
DROP TABLE IF EXISTS driver_standings     CASCADE;
DROP TABLE IF EXISTS qualifying_results   CASCADE;
DROP TABLE IF EXISTS race_results         CASCADE;
DROP TABLE IF EXISTS telemetry            CASCADE;
DROP TABLE IF EXISTS pit_stops            CASCADE;
DROP TABLE IF EXISTS laps                 CASCADE;
DROP TABLE IF EXISTS sessions             CASCADE;
DROP TABLE IF EXISTS drivers              CASCADE;
DROP TABLE IF EXISTS constructors         CASCADE;
