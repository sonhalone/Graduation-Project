"""
DataSyncService — coordinates FastF1 data fetching, transformation,
and PostgreSQL upserts.

Wraps the fastf1 library and transforms session data into ORM model
instances that are merged into the database.

Called by:
  - scripts/fetch_data.py  (on-demand CLI)
  - Scheduled background jobs (daily/weekly cron)
"""

import logging
from datetime import date

from sqlalchemy.orm import Session as DBSession

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def sync_session(
    db: DBSession,
    year: int,
    round_number: int,
    session_type: str = "R",
    include_telemetry: bool = False,
) -> dict:
    """
    Fetch a single F1 session from FastF1, transform it, and upsert into the DB.

    Parameters
    ----------
    db               : SQLAlchemy session
    year             : Championship year (e.g. 2024)
    round_number     : Round number (1-indexed)
    session_type     : 'FP1' | 'FP2' | 'FP3' | 'Q' | 'R'
    include_telemetry: If True, also fetch and store high-frequency telemetry.
                       Warning: this significantly increases runtime and DB size.

    Returns
    -------
    dict with 'session_id', 'laps_written', 'telemetry_rows_written'
    """
    import fastf1

    log.info("Fetching %d Round %d %s from FastF1...", year, round_number, session_type)
    ff1_session = fastf1.get_session(year, round_number, session_type)
    ff1_session.load(telemetry=include_telemetry, weather=True, messages=False)

    session_orm = _upsert_session(db, ff1_session, year, round_number, session_type)
    _upsert_drivers_and_constructors(db, ff1_session)
    laps_written = _upsert_laps(db, ff1_session, session_orm)
    _upsert_pit_stops(db, ff1_session, session_orm)

    tel_rows = 0
    if include_telemetry:
        tel_rows = _upsert_telemetry(db, ff1_session, session_orm)

    db.commit()
    log.info(
        "Sync complete: session_id=%d  laps=%d  telemetry_rows=%d",
        session_orm.id, laps_written, tel_rows,
    )
    return {
        "session_id": session_orm.id,
        "laps_written": laps_written,
        "telemetry_rows_written": tel_rows,
    }


def sync_race_results(db: DBSession, year: int, round_number: int) -> int:
    """Fetch and upsert race results (position, points, status) for a session."""
    import fastf1

    ff1_session = fastf1.get_session(year, round_number, "R")
    ff1_session.load(laps=False, telemetry=False, weather=False)

    from backend.app.models import Session as SessionORM, Driver, RaceResult

    session_orm = db.query(SessionORM).filter_by(
        year=year, round_number=round_number, session_type="R"
    ).first()
    if not session_orm:
        log.warning("Session not found in DB for %d R%d — run sync_session first", year, round_number)
        return 0

    written = 0
    for _, row in ff1_session.results.iterrows():
        driver = db.query(Driver).filter_by(driver_code=str(row.get("Abbreviation", "")).upper()).first()
        if not driver:
            continue

        rr = db.query(RaceResult).filter_by(
            session_id=session_orm.id, driver_id=driver.id
        ).first() or RaceResult(session_id=session_orm.id, driver_id=driver.id)

        rr.position = _safe_int(row.get("Position"))
        rr.grid_position = _safe_int(row.get("GridPosition"))
        rr.points = float(row.get("Points", 0))
        rr.laps_completed = _safe_int(row.get("NumberOfLaps"))
        rr.status = str(row.get("Status", ""))
        rr.fastest_lap = bool(row.get("FastestLap", False))

        db.merge(rr)
        written += 1

    db.commit()
    log.info("Race results upserted: %d rows for %d R%d", written, year, round_number)
    return written


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _upsert_session(db: DBSession, ff1_session, year: int, round_number: int, session_type: str):
    from backend.app.models import Session as SessionORM

    event = ff1_session.event
    circuit_id = str(event.get("OfficialEventName", "unknown")).lower().replace(" ", "_")[:50]
    circuit_name = str(event.get("Location", circuit_id))[:100]
    session_date = ff1_session.date.date() if hasattr(ff1_session.date, "date") else date.today()

    weather_data = None
    if ff1_session.weather_data is not None and not ff1_session.weather_data.empty:
        wd = ff1_session.weather_data.mean(numeric_only=True)
        weather_data = {
            "air_temp": round(float(wd.get("AirTemp", 0)), 1),
            "track_temp": round(float(wd.get("TrackTemp", 0)), 1),
            "humidity": round(float(wd.get("Humidity", 0)), 1),
            "rainfall": bool(wd.get("Rainfall", False)),
        }

    existing = db.query(SessionORM).filter_by(
        year=year, round_number=round_number, session_type=session_type
    ).first()

    if existing:
        session_orm = existing
    else:
        session_orm = SessionORM(
            year=year,
            round_number=round_number,
            circuit_id=circuit_id,
            circuit_name=circuit_name,
            session_type=session_type,
            session_date=session_date,
        )
        db.add(session_orm)
        db.flush()

    session_orm.weather = weather_data
    if ff1_session.total_laps:
        session_orm.total_laps = int(ff1_session.total_laps)

    db.flush()
    return session_orm


def _upsert_drivers_and_constructors(db: DBSession, ff1_session) -> None:
    from backend.app.models import Constructor, Driver

    if ff1_session.results is None or ff1_session.results.empty:
        return

    for _, row in ff1_session.results.iterrows():
        code = str(row.get("Abbreviation", "")).upper()[:3]
        if not code:
            continue

        team_name = str(row.get("TeamName", "Unknown"))[:100]
        constructor = db.query(Constructor).filter_by(name=team_name).first()
        if not constructor:
            constructor = Constructor(name=team_name, short_name=team_name[:30])
            db.add(constructor)
            db.flush()

        driver = db.query(Driver).filter_by(driver_code=code).first()
        if not driver:
            full_name = str(row.get("FullName", code))[:100]
            driver = Driver(
                driver_code=code,
                full_name=full_name,
                constructor_id=constructor.id,
            )
            db.add(driver)
            db.flush()
        else:
            driver.constructor_id = constructor.id


def _upsert_laps(db: DBSession, ff1_session, session_orm) -> int:
    from backend.app.models import Driver, Lap
    from backend.app.utils.tire_utils import normalise_compound

    laps_df = ff1_session.laps
    if laps_df is None or laps_df.empty:
        return 0

    written = 0
    for _, row in laps_df.iterrows():
        code = str(row.get("Driver", "")).upper()[:3]
        driver = db.query(Driver).filter_by(driver_code=code).first()
        if not driver:
            continue

        lap_number = _safe_int(row.get("LapNumber"))
        if lap_number is None:
            continue

        lap_time_s = _timedelta_to_s(row.get("LapTime"))
        compound = normalise_compound(str(row.get("Compound", "UNKNOWN")))

        existing = db.query(Lap).filter_by(
            session_id=session_orm.id,
            driver_id=driver.id,
            lap_number=lap_number,
        ).first()

        if existing:
            lap = existing
        else:
            lap = Lap(
                session_id=session_orm.id,
                driver_id=driver.id,
                lap_number=lap_number,
                tire_compound=compound,
            )
            db.add(lap)

        lap.lap_time_s = lap_time_s
        lap.sector_1_s = _timedelta_to_s(row.get("Sector1Time"))
        lap.sector_2_s = _timedelta_to_s(row.get("Sector2Time"))
        lap.sector_3_s = _timedelta_to_s(row.get("Sector3Time"))
        lap.tire_compound = compound
        lap.tire_age_laps = int(row.get("TyreLife", 1) or 1)
        lap.is_personal_best = bool(row.get("IsPersonalBest", False))
        lap.is_valid = bool(row.get("IsAccurate", True))

        db.flush()
        written += 1

    return written


def _upsert_pit_stops(db: DBSession, ff1_session, session_orm) -> None:
    from backend.app.models import Driver, PitStop
    from backend.app.utils.tire_utils import normalise_compound

    laps_df = ff1_session.laps
    if laps_df is None or laps_df.empty:
        return

    pit_laps = laps_df[laps_df["PitOutTime"].notna()]
    for _, row in pit_laps.iterrows():
        code = str(row.get("Driver", "")).upper()[:3]
        driver = db.query(Driver).filter_by(driver_code=code).first()
        if not driver:
            continue

        lap_number = _safe_int(row.get("LapNumber"))
        if lap_number is None:
            continue

        ps = PitStop(
            session_id=session_orm.id,
            driver_id=driver.id,
            lap_number=lap_number,
            compound_out=normalise_compound(str(row.get("Compound", "UNKNOWN"))),
        )
        db.merge(ps)


def _upsert_telemetry(db: DBSession, ff1_session, session_orm) -> int:
    from backend.app.models import Driver, Lap, Telemetry

    total_rows = 0
    laps_df = ff1_session.laps
    if laps_df is None or laps_df.empty:
        return 0

    for _, lap_row in laps_df.iterrows():
        code = str(lap_row.get("Driver", "")).upper()[:3]
        driver = db.query(Driver).filter_by(driver_code=code).first()
        if not driver:
            continue

        lap_number = _safe_int(lap_row.get("LapNumber"))
        lap_orm = db.query(Lap).filter_by(
            session_id=session_orm.id,
            driver_id=driver.id,
            lap_number=lap_number,
        ).first()
        if not lap_orm:
            continue

        try:
            tel = lap_row.get_telemetry()
        except Exception:
            continue

        if tel is None or tel.empty:
            continue

        for _, t in tel.iterrows():
            db.add(Telemetry(
                lap_id=lap_orm.id,
                time_ms=int(t.get("SessionTime", 0).total_seconds() * 1000) if hasattr(t.get("SessionTime"), "total_seconds") else 0,
                distance_m=float(t.get("Distance", 0)),
                speed_kmh=_safe_float(t.get("Speed")),
                throttle_pct=_safe_float(t.get("Throttle")),
                brake=bool(t.get("Brake", False)),
                gear=_safe_int(t.get("nGear")),
                rpm=_safe_int(t.get("RPM")),
                drs=bool(t.get("DRS", 0)),
                x_pos=_safe_float(t.get("X")),
                y_pos=_safe_float(t.get("Y")),
            ))
            total_rows += 1

        if total_rows % 10000 == 0:
            db.flush()

    return total_rows


# ---------------------------------------------------------------------------
# Type coercion helpers
# ---------------------------------------------------------------------------

def _safe_int(val) -> int | None:
    try:
        return int(val)
    except (TypeError, ValueError):
        return None


def _safe_float(val) -> float | None:
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _timedelta_to_s(val) -> float | None:
    """Convert a pandas Timedelta to seconds, or return None."""
    try:
        import pandas as pd
        if pd.isna(val):
            return None
        return val.total_seconds()
    except Exception:
        return None
