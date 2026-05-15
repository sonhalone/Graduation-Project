import logging
import os
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session as DBSession

from backend.app.schemas.telemetry import (
    LapSummary,
    TelemetryCompareResponse,
    TelemetryPoint,
    TelemetryResponse,
)

log = logging.getLogger(__name__)

_ALL_CHANNELS = {"speed_kmh", "throttle_pct", "brake", "gear", "rpm", "drs", "x_pos", "y_pos"}

# Maps frontend circuit IDs → every circuit_id variant stored by Jolpica or FastF1.
_CIRCUIT_ID_VARIANTS: dict[str, list[str]] = {
    "bahrain":     ["bahrain",       "bahrain_grand_prix"],
    "jeddah":      ["jeddah",        "saudi_arabian_grand_prix"],
    "albert_park": ["albert_park",   "australian_grand_prix"],
    "suzuka":      ["suzuka",        "japanese_grand_prix"],
    "shanghai":    ["shanghai",      "chinese_grand_prix"],
    "miami":       ["miami",         "miami_grand_prix"],
    "imola":       ["imola",         "emilia_romagna_grand_prix"],
    "monaco":      ["monaco",        "monaco_grand_prix"],
    "montreal":    ["villeneuve",    "canadian_grand_prix"],
    "barcelona":   ["catalunya",     "spanish_grand_prix"],
    "spielberg":   ["red_bull_ring", "austrian_grand_prix"],
    "silverstone": ["silverstone",   "british_grand_prix"],
    "hungaroring": ["hungaroring",   "hungarian_grand_prix"],
    "spa":         ["spa",           "belgian_grand_prix"],
    "zandvoort":   ["zandvoort",     "dutch_grand_prix"],
    "monza":       ["monza",         "italian_grand_prix"],
    "baku":        ["baku",          "azerbaijan_grand_prix"],
    "singapore":   ["marina_bay",    "singapore_grand_prix"],
    "austin":      ["americas",      "united_states_grand_prix"],
    "mexico_city": ["rodriguez",     "mexico_city_grand_prix"],
    "interlagos":  ["interlagos",    "sao_paulo_grand_prix"],
    "las_vegas":   ["las_vegas",     "las_vegas_grand_prix"],
    "lusail":      ["losail",        "lusail",            "qatar_grand_prix"],
    "yas_marina":  ["yas_marina",    "abu_dhabi_grand_prix"],
}


def _fastf1_cache_dir() -> str:
    root = Path(__file__).resolve().parents[4]
    return os.getenv("FASTF1_CACHE_DIR", str(root / "data" / "cache"))


# ---------------------------------------------------------------------------
# Session resolution
# ---------------------------------------------------------------------------

def resolve_session_id(db: DBSession, circuit_id: str, year: int) -> int:
    """Return the race session ID for the given circuit and year."""
    candidates = list({circuit_id} | set(_CIRCUIT_ID_VARIANTS.get(circuit_id, [])))
    param_names = [f"c{i}" for i in range(len(candidates))]
    placeholders = ", ".join(f":{n}" for n in param_names)
    params: dict = {n: v for n, v in zip(param_names, candidates)}
    params["year"] = year

    row = db.execute(
        text(f"""
            SELECT id FROM sessions
            WHERE circuit_id IN ({placeholders})
              AND year = :year
              AND session_type = 'R'
            ORDER BY id DESC LIMIT 1
        """),
        params,
    ).fetchone()
    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"No race session found for circuit '{circuit_id}' in {year}.",
        )
    return row[0]


def _fetch_session(db: DBSession, session_id: int):
    """Return (id, year, circuit_name, round_number, session_type)."""
    row = db.execute(
        text("""
            SELECT id, year, circuit_name, round_number, session_type
            FROM sessions WHERE id = :sid
        """),
        {"sid": session_id},
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    return row


# ---------------------------------------------------------------------------
# Lap lookup
# ---------------------------------------------------------------------------

def _fetch_lap(db: DBSession, session_id: int, driver_code: str, lap_number: int) -> LapSummary:
    row = db.execute(text("""
        SELECT
            l.id, l.lap_number, d.driver_code,
            l.lap_time_s, l.sector_1_s, l.sector_2_s, l.sector_3_s,
            l.tire_compound, l.tire_age_laps, l.is_valid
        FROM laps l
        JOIN drivers d ON d.id = l.driver_id
        WHERE l.session_id = :sid
          AND d.driver_code = :code
          AND l.lap_number = :lap
    """), {"sid": session_id, "code": driver_code.upper(), "lap": lap_number}).fetchone()

    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"Lap {lap_number} for driver {driver_code} not found in session {session_id}",
        )

    return LapSummary(
        lap_id=row[0],
        lap_number=row[1],
        driver_code=row[2],
        lap_time_s=row[3],
        sector_1_s=row[4],
        sector_2_s=row[5],
        sector_3_s=row[6],
        tire_compound=row[7],
        tire_age_laps=row[8],
        is_valid=row[9],
    )


# ---------------------------------------------------------------------------
# Telemetry — DB fetch
# ---------------------------------------------------------------------------

def _fetch_telemetry(db: DBSession, lap_id: int) -> list[TelemetryPoint]:
    rows = db.execute(text("""
        SELECT time_ms, distance_m, speed_kmh, throttle_pct, brake,
               gear, rpm, drs, x_pos, y_pos
        FROM telemetry
        WHERE lap_id = :lap_id
        ORDER BY time_ms
    """), {"lap_id": lap_id}).fetchall()

    return [
        TelemetryPoint(
            time_ms=r[0], distance_m=r[1], speed_kmh=r[2], throttle_pct=r[3],
            brake=r[4], gear=r[5], rpm=r[6], drs=r[7], x_pos=r[8], y_pos=r[9],
        )
        for r in rows
    ]


# ---------------------------------------------------------------------------
# Telemetry — FastF1 on-demand fetch + cache
# ---------------------------------------------------------------------------

def _fetch_telemetry_live(
    db: DBSession,
    lap_id: int,
    year: int,
    round_number: int,
    session_type: str,
    driver_code: str,
    lap_number: int,
) -> list[TelemetryPoint]:
    """Fetch telemetry from FastF1 when the DB has none; persist results for next time.

    The first call for a session downloads data from the FastF1 CDN and may take
    10–60 s depending on connection speed.  FastF1 caches the session file locally
    so subsequent calls are instant.
    """
    try:
        import pandas as pd
        import fastf1

        cache_dir = _fastf1_cache_dir()
        Path(cache_dir).mkdir(parents=True, exist_ok=True)
        fastf1.Cache.enable_cache(cache_dir)

        log.info(
            "FastF1 on-demand: loading %d R%02d %s for %s lap %d …",
            year, round_number, session_type, driver_code, lap_number,
        )
        session = fastf1.get_session(year, int(round_number), session_type)
        session.load(telemetry=True, laps=True, weather=False, messages=False)

        driver_laps = session.laps.pick_drivers(driver_code.upper())
        mask = driver_laps["LapNumber"] == int(lap_number)
        if not mask.any():
            log.warning("FastF1: lap %d not found for %s", lap_number, driver_code)
            return []

        tel = driver_laps[mask].iloc[0].get_telemetry()
        if tel is None or tel.empty:
            return []

        def _f(series_val):
            try:
                return float(series_val) if pd.notna(series_val) else None
            except Exception:
                return None

        def _i(series_val):
            try:
                return int(series_val) if pd.notna(series_val) else None
            except Exception:
                return None

        points: list[TelemetryPoint] = []
        rows_to_insert: list[dict] = []

        for _, t in tel.iterrows():
            try:
                time_ms = int(t["Time"].total_seconds() * 1000)
            except Exception:
                continue

            distance_m  = _f(t.get("Distance")) or 0.0
            speed_kmh   = _f(t.get("Speed"))
            throttle    = _f(t.get("Throttle"))
            brake       = bool(t.get("Brake", False))
            gear        = _i(t.get("nGear"))
            rpm         = _i(t.get("RPM"))
            drs         = bool(t.get("DRS", False))
            x_pos       = _f(t.get("X"))
            y_pos       = _f(t.get("Y"))

            rows_to_insert.append({
                "lap_id": lap_id,  "time_ms": time_ms, "distance_m": distance_m,
                "speed_kmh": speed_kmh, "throttle_pct": throttle, "brake": brake,
                "gear": gear,  "rpm": rpm,  "drs": drs,
                "x_pos": x_pos, "y_pos": y_pos,
            })
            points.append(TelemetryPoint(
                time_ms=time_ms,  distance_m=distance_m, speed_kmh=speed_kmh,
                throttle_pct=throttle, brake=brake, gear=gear, rpm=rpm,
                drs=drs, x_pos=x_pos,  y_pos=y_pos,
            ))

        if rows_to_insert:
            db.execute(
                text("""
                    INSERT INTO telemetry
                        (lap_id, time_ms, distance_m, speed_kmh, throttle_pct,
                         brake, gear, rpm, drs, x_pos, y_pos)
                    VALUES (:lap_id, :time_ms, :distance_m, :speed_kmh, :throttle_pct,
                            :brake, :gear, :rpm, :drs, :x_pos, :y_pos)
                    ON CONFLICT (lap_id, time_ms) DO NOTHING
                """),
                rows_to_insert,
            )
            db.commit()
            log.info("FastF1: cached %d telemetry points for lap %d / %s", len(points), lap_number, driver_code)

        return points

    except Exception as exc:
        log.warning("FastF1 on-demand telemetry failed: %s", exc)
        return []


# ---------------------------------------------------------------------------
# Channel filtering
# ---------------------------------------------------------------------------

def _filter_channels(points: list[TelemetryPoint], channels: list[str]) -> list[TelemetryPoint]:
    if not channels:
        return points
    requested = {c.lower() for c in channels}
    filtered = []
    for p in points:
        filtered.append(TelemetryPoint(
            time_ms=p.time_ms,
            distance_m=p.distance_m,
            speed_kmh=p.speed_kmh    if "speed"    in requested or "speed_kmh"    in requested else None,
            throttle_pct=p.throttle_pct if "throttle" in requested or "throttle_pct" in requested else None,
            brake=p.brake            if "brake"    in requested else None,
            gear=p.gear              if "gear"     in requested else None,
            rpm=p.rpm                if "rpm"      in requested else None,
            drs=p.drs                if "drs"      in requested else None,
            x_pos=p.x_pos            if "x_pos"    in requested or "position" in requested else None,
            y_pos=p.y_pos            if "y_pos"    in requested or "position" in requested else None,
        ))
    return filtered


# ---------------------------------------------------------------------------
# Public service functions
# ---------------------------------------------------------------------------

def get_telemetry(
    db: DBSession,
    session_id: int,
    driver_code: str,
    lap_number: int,
    channels: list[str] | None = None,
) -> TelemetryResponse:
    session_row = _fetch_session(db, session_id)   # (id, year, circuit_name, round_number, session_type)
    lap_summary = _fetch_lap(db, session_id, driver_code, lap_number)
    telemetry_points = _fetch_telemetry(db, lap_summary.lap_id)

    if not telemetry_points:
        telemetry_points = _fetch_telemetry_live(
            db,
            lap_id=lap_summary.lap_id,
            year=session_row[1],
            round_number=session_row[3],
            session_type=session_row[4],
            driver_code=driver_code,
            lap_number=lap_number,
        )

    if channels:
        telemetry_points = _filter_channels(telemetry_points, channels)

    return TelemetryResponse(
        session_id=session_row[0],
        year=session_row[1],
        circuit_name=session_row[2],
        lap=lap_summary,
        telemetry=telemetry_points,
    )


def compare_telemetry(
    db: DBSession,
    session_id: int,
    driver_a: str,
    driver_b: str,
    lap_number: int,
) -> TelemetryCompareResponse:
    session_row = _fetch_session(db, session_id)
    lap_a = _fetch_lap(db, session_id, driver_a, lap_number)
    lap_b = _fetch_lap(db, session_id, driver_b, lap_number)

    tel_a = _fetch_telemetry(db, lap_a.lap_id)
    if not tel_a:
        tel_a = _fetch_telemetry_live(
            db, lap_a.lap_id,
            year=session_row[1], round_number=session_row[3], session_type=session_row[4],
            driver_code=driver_a, lap_number=lap_number,
        )

    tel_b = _fetch_telemetry(db, lap_b.lap_id)
    if not tel_b:
        tel_b = _fetch_telemetry_live(
            db, lap_b.lap_id,
            year=session_row[1], round_number=session_row[3], session_type=session_row[4],
            driver_code=driver_b, lap_number=lap_number,
        )

    return TelemetryCompareResponse(
        session_id=session_row[0],
        year=session_row[1],
        circuit_name=session_row[2],
        lap_number=lap_number,
        driver_a=lap_a,
        driver_b=lap_b,
        telemetry_a=tel_a,
        telemetry_b=tel_b,
    )
