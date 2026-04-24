from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.schemas.telemetry import TelemetryCompareResponse, TelemetryResponse
from backend.app.services import telemetry_service

router = APIRouter()


def _resolve_session(
    db: Session,
    session_id: int | None,
    circuit_id: str | None,
    year: int | None,
) -> int:
    if session_id is not None:
        return session_id
    if not circuit_id or not year:
        raise HTTPException(
            status_code=400,
            detail="Provide either session_id or both circuit_id and year.",
        )
    return telemetry_service.resolve_session_id(db, circuit_id, year)


@router.get("", response_model=TelemetryResponse, summary="Lap telemetry data")
def get_telemetry(
    driver_id: str = Query(..., min_length=3, max_length=3, description="3-letter driver code"),
    lap_number: int = Query(..., ge=1, description="Lap number within the session"),
    session_id: int | None = Query(None, description="Session ID from the sessions table"),
    circuit_id: str | None = Query(None, description="Circuit identifier (use with year)"),
    year: int | None = Query(None, ge=2010, le=2025, description="Season year (use with circuit_id)"),
    channels: str | None = Query(None, description="Comma-separated channels: speed,throttle,brake,gear,rpm,drs"),
    db: Session = Depends(get_db),
):
    """
    Return high-frequency telemetry for a specific driver lap.

    Identify the session via `session_id` OR via `circuit_id` + `year` (race session).
    Use `channels` to request a subset (e.g. `speed,throttle`).
    """
    resolved_session_id = _resolve_session(db, session_id, circuit_id, year)
    channel_list = [c.strip() for c in channels.split(",") if c.strip()] if channels else None
    return telemetry_service.get_telemetry(
        db,
        session_id=resolved_session_id,
        driver_code=driver_id,
        lap_number=lap_number,
        channels=channel_list,
    )


@router.get("/compare", response_model=TelemetryCompareResponse, summary="Overlay telemetry from two drivers")
def compare_telemetry(
    driver_a: str = Query(..., min_length=3, max_length=3, description="First driver code"),
    driver_b: str = Query(..., min_length=3, max_length=3, description="Second driver code"),
    lap_number: int = Query(..., ge=1, description="Lap number to compare"),
    session_id: int | None = Query(None, description="Session ID"),
    circuit_id: str | None = Query(None, description="Circuit identifier (use with year)"),
    year: int | None = Query(None, ge=2010, le=2025, description="Season year (use with circuit_id)"),
    db: Session = Depends(get_db),
):
    """
    Overlay telemetry from two drivers on the same lap for side-by-side comparison.

    Identify the session via `session_id` OR via `circuit_id` + `year`.
    """
    resolved_session_id = _resolve_session(db, session_id, circuit_id, year)
    return telemetry_service.compare_telemetry(
        db,
        session_id=resolved_session_id,
        driver_a=driver_a,
        driver_b=driver_b,
        lap_number=lap_number,
    )
