from pydantic import BaseModel, Field


class LapTimePredictRequest(BaseModel):
    driver_code: str = Field(..., description="3-letter driver code, e.g. 'VER'")
    circuit_id: str = Field(..., description="Circuit identifier, e.g. 'monza'")
    tire_compound: str = Field(..., description="SOFT | MEDIUM | HARD | INTER | WET")
    tire_age_laps: int = Field(..., ge=1, description="Number of laps on current set")
    fuel_load_kg: float = Field(..., ge=0, le=110, description="Estimated fuel load in kg")
    track_temp_c: float = Field(..., description="Track surface temperature in °C")
    air_temp_c: float = Field(..., description="Ambient air temperature in °C")
    lap_number: int = Field(..., ge=1, description="Lap number in the race")
    total_laps: int = Field(..., ge=1, description="Total race distance in laps")


class LapTimePredictResponse(BaseModel):
    predicted_lap_time_s: float = Field(..., description="Predicted lap time in seconds")
    confidence_interval_low_s: float
    confidence_interval_high_s: float
    model_version: str


class LapHistoryItem(BaseModel):
    lap_number: int
    lap_time_s: float | None
    tire_compound: str
    tire_age_laps: int
    is_personal_best: bool


class LapTimeHistoryResponse(BaseModel):
    driver_code: str
    session_id: int
    laps: list[LapHistoryItem]
