from pydantic import BaseModel, Field


class RecommendationRequest(BaseModel):
    driver_code: str = Field(..., description="3-letter driver code")
    circuit_id: str
    year: int = Field(..., ge=2010, le=2025)
    current_lap: int = Field(..., ge=1)
    total_laps: int = Field(..., ge=1)
    current_compound: str = Field(..., description="Current tire compound")
    tire_age_laps: int = Field(..., ge=1)
    current_position: int = Field(..., ge=1)
    gap_ahead_s: float = Field(0.0, description="Gap to car ahead in seconds")
    gap_behind_s: float = Field(0.0, description="Gap to car behind in seconds")
    track_temp_c: float = Field(30.0)


class PitWindowRecommendation(BaseModel):
    earliest_lap: int
    optimal_lap: int
    latest_lap: int
    compound_recommendation: str
    urgency: str    # LOW | MEDIUM | HIGH | CRITICAL
    reason: str


class RecommendationResponse(BaseModel):
    driver_code: str
    current_lap: int
    should_pit_now: bool
    pit_window: PitWindowRecommendation
    tire_degradation_pct: float = Field(..., description="Estimated tire degradation 0–100%")
    undercut_threat: bool
    overcut_opportunity: bool
    notes: str
