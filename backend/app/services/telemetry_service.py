from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session as DBSession

from backend.app.schemas.telemetry import (
    LapSummary,
    TelemetryCompareResponse,
    TelemetryPoint,
    TelemetryResponse,
)

_ALL_CHANNELS = {"speed_kmh", "throttle_pct", "brake", "gear", "rpm", "drs", "x_pos", "y_pos"}


def resolve_session_id(db: DBSession, circuit_id: str, year: int) -> int:
    """Return the race session ID for the given circuit and year."""
    row = db.execute(
        text("""
            SELECT id FROM sessions
            WHERE circuit_id = :circuit AND year = :year AND session_type = 'R'
            ORDER BY id DESC LIMIT 1
        """),
        {"circuit": circuit_id, "year": year},
    ).fetchone()
    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"No race session found for circuit '{circuit_id}' in {year}.",
        )
    return row[0]


def _fetch_session(db: DBSession, session_id: int):
    row = db.execute(
        text("SELECT id, year, circuit_name FROM sessions WHERE id = :sid"),
        {"sid": session_id},
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    return row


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
            time_ms=r[0],
            distance_m=r[1],
            speed_kmh=r[2],
            throttle_pct=r[3],
            brake=r[4],
            gear=r[5],
            rpm=r[6],
            drs=r[7],
            x_pos=r[8],
            y_pos=r[9],
        )
        for r in rows
    ]


def _filter_channels(points: list[TelemetryPoint], channels: list[str]) -> list[TelemetryPoint]:
    """Null-out any channel not requested (keeps time_ms and distance_m always)."""
    if not channels:
        return points
    requested = {c.lower() for c in channels}
    filtered = []
    for p in points:
        filtered.append(TelemetryPoint(
            time_ms=p.time_ms,
            distance_m=p.distance_m,
            speed_kmh=p.speed_kmh if "speed" in requested or "speed_kmh" in requested else None,
            throttle_pct=p.throttle_pct if "throttle" in requested or "throttle_pct" in requested else None,
            brake=p.brake if "brake" in requested else None,
            gear=p.gear if "gear" in requested else None,
            rpm=p.rpm if "rpm" in requested else None,
            drs=p.drs if "drs" in requested else None,
            x_pos=p.x_pos if "x_pos" in requested or "position" in requested else None,
            y_pos=p.y_pos if "y_pos" in requested or "position" in requested else None,
        ))
    return filtered


def get_telemetry(
    db: DBSession,
    session_id: int,
    driver_code: str,
    lap_number: int,
    channels: list[str] | None = None,
) -> TelemetryResponse:
    session_row = _fetch_session(db, session_id)
    lap_summary = _fetch_lap(db, session_id, driver_code, lap_number)
    telemetry_points = _fetch_telemetry(db, lap_summary.lap_id)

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
    tel_b = _fetch_telemetry(db, lap_b.lap_id)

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
