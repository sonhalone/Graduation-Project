from fastapi import APIRouter

from backend.app.api.v1.endpoints import lap_time, strategy, rankings, telemetry, recommendations

api_router = APIRouter()

api_router.include_router(lap_time.router,       prefix="/lap-times",       tags=["Lap Times"])
api_router.include_router(strategy.router,       prefix="/strategies",      tags=["Strategy"])
api_router.include_router(rankings.router,       prefix="/rankings",        tags=["Rankings"])
api_router.include_router(telemetry.router,      prefix="/telemetry",       tags=["Telemetry"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["Recommendations"])
