from sqlalchemy.orm import Session as DBSession

from backend.app.ml.inference.pit_optimizer import degradation_pct, optimal_pit_window
from backend.app.schemas.recommendation import (
    PitWindowRecommendation,
    RecommendationRequest,
    RecommendationResponse,
)
from backend.app.utils.tire_utils import COMPOUND_DEGRADATION_RATE

# Degradation threshold at which pitting becomes urgent
_URGENT_DEG_PCT = 75.0
_CRITICAL_DEG_PCT = 90.0

# Gap thresholds (seconds) for undercut/overcut decisions
_UNDERCUT_THREAT_GAP = 2.5
_OVERCUT_OPPORTUNITY_GAP = 3.0


def recommend(db: DBSession, req: RecommendationRequest) -> RecommendationResponse:
    deg = degradation_pct(req.current_compound, req.tire_age_laps)

    window = optimal_pit_window(
        current_lap=req.current_lap,
        total_laps=req.total_laps,
        current_compound=req.current_compound,
        tire_age_laps=req.tire_age_laps,
        track_temp_c=req.track_temp_c,
    )

    # Recommend next compound based on current
    compound_rotation = {
        "SOFT": "MEDIUM",
        "MEDIUM": "HARD",
        "HARD": "MEDIUM",
        "INTER": "SOFT",
        "WET": "INTER",
        "UNKNOWN": "MEDIUM",
    }
    next_compound = compound_rotation.get(req.current_compound.upper(), "MEDIUM")

    # Urgency level
    if deg >= _CRITICAL_DEG_PCT:
        urgency = "CRITICAL"
        reason = "Tire is critically degraded — pit immediately."
    elif deg >= _URGENT_DEG_PCT:
        urgency = "HIGH"
        reason = "Significant tire wear — consider pitting within 3 laps."
    elif req.current_lap >= window["optimal_lap"] - 2:
        urgency = "MEDIUM"
        reason = "Approaching optimal pit window."
    else:
        urgency = "LOW"
        reason = "Tire in good condition. Monitor degradation."

    should_pit_now = (
        deg >= _CRITICAL_DEG_PCT
        or req.current_lap >= window["optimal_lap"]
    )

    undercut_threat = (
        0 < req.gap_behind_s <= _UNDERCUT_THREAT_GAP
        and deg >= 50.0
    )
    overcut_opportunity = (
        req.gap_ahead_s >= _OVERCUT_OPPORTUNITY_GAP
        and deg < 60.0
    )

    if undercut_threat:
        reason += " Undercut threat from behind — pit or defend position."
    if overcut_opportunity:
        reason += " Overcut opportunity — stay out to gain track position."

    pit_window = PitWindowRecommendation(
        earliest_lap=window["earliest_lap"],
        optimal_lap=window["optimal_lap"],
        latest_lap=window["latest_lap"],
        compound_recommendation=next_compound,
        urgency=urgency,
        reason=reason,
    )

    return RecommendationResponse(
        driver_code=req.driver_code,
        current_lap=req.current_lap,
        should_pit_now=should_pit_now,
        pit_window=pit_window,
        tire_degradation_pct=deg,
        undercut_threat=undercut_threat,
        overcut_opportunity=overcut_opportunity,
        notes=f"Based on {req.tire_age_laps} laps on {req.current_compound} tires.",
    )
