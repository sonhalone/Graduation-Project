from pydantic import BaseModel


class TelemetryPoint(BaseModel):
    time_ms: int
    distance_m: float
    speed_kmh: float | None
    throttle_pct: float | None
    brake: bool | None
    gear: int | None
    rpm: int | None
    drs: bool | None
    x_pos: float | None
    y_pos: float | None


class LapSummary(BaseModel):
    lap_id: int
    lap_number: int
    driver_code: str
    lap_time_s: float | None
    sector_1_s: float | None
    sector_2_s: float | None
    sector_3_s: float | None
    tire_compound: str
    tire_age_laps: int
    is_valid: bool


class TelemetryResponse(BaseModel):
    session_id: int
    year: int
    circuit_name: str
    lap: LapSummary
    telemetry: list[TelemetryPoint]


class TelemetryCompareResponse(BaseModel):
    session_id: int
    year: int
    circuit_name: str
    lap_number: int
    driver_a: LapSummary
    driver_b: LapSummary
    telemetry_a: list[TelemetryPoint]
    telemetry_b: list[TelemetryPoint]
