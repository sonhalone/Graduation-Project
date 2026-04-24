from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.schemas.lap_time import (
    LapTimePredictRequest,
    LapTimePredictResponse,
    LapTimeHistoryResponse,
)
from backend.app.services import lap_time_service

router = APIRouter()


@router.post("", response_model=LapTimePredictResponse, summary="Predict lap time")
def predict_lap_time(
    req: LapTimePredictRequest,
    db: Session = Depends(get_db),
):
    """
    Predict a driver's lap time given tire, fuel, and environmental conditions.

    Returns the predicted time in seconds with a 95% confidence interval.
    """
    return lap_time_service.predict(db, req)


@router.get("/history", response_model=LapTimeHistoryResponse, summary="Lap time history")
def get_lap_time_history(
    driver_id: str = Query(..., min_length=3, max_length=3, description="3-letter driver code"),
    session_id: int = Query(..., description="Session ID"),
    tire_compound: str | None = Query(None, description="Filter by compound: SOFT | MEDIUM | HARD | INTER | WET"),
    db: Session = Depends(get_db),
):
    """
    Retrieve historical lap times for a driver in a specific session.

    Optionally filter by tire compound.
    """
    return lap_time_service.get_history(db, driver_id, session_id, tire_compound)
