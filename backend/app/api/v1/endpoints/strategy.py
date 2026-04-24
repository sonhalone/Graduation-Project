from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.schemas.strategy import (
    StrategyComparisonResponse,
    StrategySimulateRequest,
    StrategySimulateResponse,
)
from backend.app.services import strategy_service

router = APIRouter()


@router.post("/simulate", response_model=StrategySimulateResponse, summary="Simulate race strategy")
def simulate_strategy(
    req: StrategySimulateRequest,
    db: Session = Depends(get_db),
):
    """
    Simulate one-stop, two-stop, and three-stop race strategies for a given driver and circuit.

    Returns all strategy options ranked by projected total race time, with the recommended strategy flagged.
    """
    return strategy_service.simulate(db, req)


@router.get("/comparison", response_model=StrategyComparisonResponse, summary="Compare race strategies")
def compare_strategies(
    session_id: int = Query(..., description="Session ID to compare against"),
    driver_id: str = Query(..., min_length=3, max_length=3, description="3-letter driver code"),
    strategies: str = Query(..., description="Comma-separated strategy types: ONE_STOP,TWO_STOP,THREE_STOP"),
    db: Session = Depends(get_db),
):
    """
    Compare multiple strategies side-by-side for a given race session and driver.

    Pass `strategies` as a comma-separated list, e.g. `ONE_STOP,TWO_STOP`.
    Returns each strategy's projected total race time and delta versus the fastest option.
    """
    strategy_list = [s.strip().upper() for s in strategies.split(",") if s.strip()]
    return strategy_service.compare_strategies(db, session_id, driver_id, strategy_list)
