from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session as DBSession

from backend.app.ml.inference import lap_time_predictor
from backend.app.schemas.lap_time import (
    LapHistoryItem,
    LapTimePredictRequest,
    LapTimePredictResponse,
    LapTimeHistoryResponse,
)


def predict(db: DBSession, req: LapTimePredictRequest) -> LapTimePredictResponse:
    result = lap_time_predictor.predict(
        driver_code=req.driver_code,
        circuit_id=req.circuit_id,
        tire_compound=req.tire_compound,
        tire_age_laps=req.tire_age_laps,
        fuel_load_kg=req.fuel_load_kg,
        track_temp_c=req.track_temp_c,
        air_temp_c=req.air_temp_c,
        lap_number=req.lap_number,
        total_laps=req.total_laps,
    )
    return LapTimePredictResponse(**result)


def get_history(
    db: DBSession,
    driver_code: str,
    session_id: int,
    tire_compound: str | None = None,
) -> LapTimeHistoryResponse:
    session_row = db.execute(
        text("SELECT id FROM sessions WHERE id = :sid"),
        {"sid": session_id},
    ).fetchone()
    if not session_row:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    query = """
        SELECT l.lap_number, l.lap_time_s, l.tire_compound, l.tire_age_laps, l.is_personal_best
        FROM laps l
        JOIN drivers d ON d.id = l.driver_id
        WHERE l.session_id = :sid
          AND d.driver_code = :code
          AND l.is_valid = TRUE
    """
    params: dict = {"sid": session_id, "code": driver_code.upper()}

    if tire_compound:
        query += " AND l.tire_compound = :compound"
        params["compound"] = tire_compound.upper()

    query += " ORDER BY l.lap_number"

    rows = db.execute(text(query), params).fetchall()

    laps = [
        LapHistoryItem(
            lap_number=r[0],
            lap_time_s=r[1],
            tire_compound=r[2],
            tire_age_laps=r[3],
            is_personal_best=r[4],
        )
        for r in rows
    ]

    return LapTimeHistoryResponse(
        driver_code=driver_code.upper(),
        session_id=session_id,
        laps=laps,
    )
