from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.schemas.ranking import (
    ConstructorRankingsResponse,
    DriverRankingsResponse,
    DriverStatsResponse,
    RankingsResponse,
)
from backend.app.services import ranking_service

router = APIRouter()


@router.get("", response_model=RankingsResponse, summary="Driver and constructor standings (combined)")
def get_rankings(
    year: int = Query(..., ge=2000, le=2025, description="Championship year"),
    round: int | None = Query(None, ge=1, description="Round number — omit for latest"),
    db: Session = Depends(get_db),
):
    """
    Return driver and constructor championship standings for a given year and round.

    Omit `round` to get the most recent available standings.
    """
    return ranking_service.get_rankings(db, year=year, round_number=round)


@router.get("/drivers", response_model=DriverRankingsResponse, summary="Driver rankings by performance metric")
def get_driver_rankings(
    season: int = Query(..., ge=2000, le=2025, description="Season year"),
    circuit_id: str | None = Query(None, description="Filter by circuit slug"),
    metric: str = Query("RACE_PACE", description="RACE_PACE | QUALIFYING_PACE | CONSISTENCY"),
    db: Session = Depends(get_db),
):
    """
    Return driver rankings for a season ranked by a performance metric.

    - `RACE_PACE` — average race lap time (lower is better)
    - `QUALIFYING_PACE` — best qualifying time (lower is better)
    - `CONSISTENCY` — lap time standard deviation (lower is better)
    """
    return ranking_service.get_driver_rankings(db, season=season, circuit_id=circuit_id, metric=metric)


@router.get("/constructors", response_model=ConstructorRankingsResponse, summary="Constructor rankings")
def get_constructor_rankings(
    season: int = Query(..., ge=2000, le=2025, description="Season year"),
    db: Session = Depends(get_db),
):
    """
    Return constructor/team rankings for a season ranked by total points scored.
    """
    return ranking_service.get_constructor_rankings(db, season=season)


@router.get("/drivers/{driver_id}/stats", response_model=DriverStatsResponse, summary="Driver career statistics")
def get_driver_stats(
    driver_id: str,
    db: Session = Depends(get_db),
):
    """
    Return detailed career statistics for a single driver.

    Includes total races, wins, points, best championship position, and lap time averages.
    """
    return ranking_service.get_driver_stats(db, driver_code=driver_id)
