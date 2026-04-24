from pydantic import BaseModel, Field


class StintSchema(BaseModel):
    stint_number: int
    compound: str
    start_lap: int
    end_lap: int
    laps: int
    avg_lap_time_s: float
    total_time_s: float


class StrategyOption(BaseModel):
    strategy_type: str           # ONE_STOP | TWO_STOP | THREE_STOP
    pit_laps: list[int]
    stints: list[StintSchema]
    total_race_time_s: float
    total_pit_time_s: float
    recommended: bool


class StrategySimulateRequest(BaseModel):
    driver_code: str = Field(..., description="3-letter driver code")
    circuit_id: str = Field(..., description="Circuit identifier")
    year: int = Field(..., ge=2010, le=2025)
    total_laps: int = Field(..., ge=1)
    starting_compound: str = Field("MEDIUM", description="SOFT | MEDIUM | HARD")
    fuel_load_kg: float = Field(105.0, ge=0, le=110)
    track_temp_c: float = Field(30.0)
    air_temp_c: float = Field(25.0)


class StrategySimulateResponse(BaseModel):
    driver_code: str
    circuit_id: str
    year: int
    strategies: list[StrategyOption]
    recommended_strategy: str


class StrategyComparisonItem(BaseModel):
    strategy_type: str
    total_race_time_s: float
    delta_s: float
    pit_laps: list[int]
    recommended: bool


class StrategyComparisonResponse(BaseModel):
    session_id: int
    driver_code: str
    strategies: list[StrategyComparisonItem]
