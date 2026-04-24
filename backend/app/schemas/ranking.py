from pydantic import BaseModel


class DriverRankingItem(BaseModel):
    position: int
    driver_code: str
    full_name: str
    nationality: str | None
    constructor_name: str | None
    points: float
    wins: int


class ConstructorRankingItem(BaseModel):
    position: int
    constructor_name: str
    nationality: str | None
    points: float
    wins: int


class RankingsResponse(BaseModel):
    year: int
    round_number: int
    driver_standings: list[DriverRankingItem]
    constructor_standings: list[ConstructorRankingItem]


class DriverRankingEntry(BaseModel):
    rank: int
    driver_code: str
    driver_name: str
    constructor: str | None
    score: float
    races_analyzed: int


class DriverRankingsResponse(BaseModel):
    season: int
    metric: str
    rankings: list[DriverRankingEntry]


class ConstructorRankingEntry(BaseModel):
    rank: int
    constructor_name: str
    nationality: str | None
    score: float
    races_analyzed: int


class ConstructorRankingsResponse(BaseModel):
    season: int
    rankings: list[ConstructorRankingEntry]


class DriverStatsResponse(BaseModel):
    driver_code: str
    full_name: str
    nationality: str | None
    constructor: str | None
    seasons_active: int
    total_races: int
    total_wins: int
    total_points: float
    best_championship_position: int | None
    avg_lap_time_s: float | None
    best_lap_time_s: float | None
