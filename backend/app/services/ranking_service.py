from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session as DBSession

from backend.app.schemas.ranking import (
    ConstructorRankingEntry,
    ConstructorRankingItem,
    ConstructorRankingsResponse,
    DriverRankingEntry,
    DriverRankingItem,
    DriverRankingsResponse,
    DriverStatsResponse,
    RankingsResponse,
)
from backend.app.utils.cache import ttl_cache

_VALID_METRICS = {"RACE_PACE", "QUALIFYING_PACE", "CONSISTENCY"}


def _latest_round(db: DBSession, year: int) -> int:
    row = db.execute(
        text("SELECT MAX(round_number) FROM driver_standings WHERE year = :year"),
        {"year": year},
    ).fetchone()
    return int(row[0]) if row and row[0] else 1


@ttl_cache(ttl_seconds=300)
def _driver_standings(db: DBSession, year: int, round_number: int) -> list[DriverRankingItem]:
    rows = db.execute(text("""
        SELECT
            ds.position,
            d.driver_code,
            d.full_name,
            d.nationality,
            c.name AS constructor_name,
            ds.points,
            ds.wins
        FROM driver_standings ds
        JOIN drivers d ON d.id = ds.driver_id
        LEFT JOIN constructors c ON c.id = d.constructor_id
        WHERE ds.year = :year AND ds.round_number = :round
        ORDER BY ds.position
    """), {"year": year, "round": round_number}).fetchall()

    return [
        DriverRankingItem(
            position=r[0],
            driver_code=r[1],
            full_name=r[2],
            nationality=r[3],
            constructor_name=r[4],
            points=r[5],
            wins=r[6],
        )
        for r in rows
    ]


@ttl_cache(ttl_seconds=300)
def _constructor_standings(db: DBSession, year: int, round_number: int) -> list[ConstructorRankingItem]:
    rows = db.execute(text("""
        SELECT
            cs.position,
            c.name,
            c.nationality,
            cs.points,
            cs.wins
        FROM constructor_standings cs
        JOIN constructors c ON c.id = cs.constructor_id
        WHERE cs.year = :year AND cs.round_number = :round
        ORDER BY cs.position
    """), {"year": year, "round": round_number}).fetchall()

    return [
        ConstructorRankingItem(
            position=r[0],
            constructor_name=r[1],
            nationality=r[2],
            points=r[3],
            wins=r[4],
        )
        for r in rows
    ]


def get_rankings(db: DBSession, year: int, round_number: int | None) -> RankingsResponse:
    if round_number is None:
        round_number = _latest_round(db, year)

    drivers = _driver_standings(db, year, round_number)
    constructors = _constructor_standings(db, year, round_number)

    return RankingsResponse(
        year=year,
        round_number=round_number,
        driver_standings=drivers,
        constructor_standings=constructors,
    )


def get_driver_rankings(
    db: DBSession,
    season: int,
    circuit_id: str | None,
    metric: str,
) -> DriverRankingsResponse:
    metric = metric.upper()
    if metric not in _VALID_METRICS:
        raise HTTPException(status_code=400, detail=f"Invalid metric. Must be one of {_VALID_METRICS}")

    if metric == "RACE_PACE":
        circuit_filter = "AND s.circuit_id = :circuit" if circuit_id else ""
        params: dict = {"year": season}
        if circuit_id:
            params["circuit"] = circuit_id
        rows = db.execute(text(f"""
            SELECT
                d.driver_code,
                d.full_name,
                c.name,
                COALESCE(SUM(rr.points), 0) AS score,
                COUNT(DISTINCT s.round_number) AS races
            FROM race_results rr
            JOIN sessions s ON s.id = rr.session_id
            JOIN drivers d ON d.id = rr.driver_id
            LEFT JOIN constructors c ON c.id = rr.constructor_id
            WHERE s.year = :year
              AND s.session_type = 'R'
              {circuit_filter}
            GROUP BY d.driver_code, d.full_name, c.name
            ORDER BY score DESC
        """), params).fetchall()
    elif metric == "QUALIFYING_PACE":
        circuit_filter = "AND s.circuit_id = :circuit" if circuit_id else ""
        params = {"year": season}
        if circuit_id:
            params["circuit"] = circuit_id
        rows = db.execute(text(f"""
            SELECT
                d.driver_code,
                d.full_name,
                c.name,
                MIN(LEAST(
                    COALESCE(qr.q3_time_s, 9999),
                    COALESCE(qr.q2_time_s, 9999),
                    COALESCE(qr.q1_time_s, 9999)
                )) AS score,
                COUNT(DISTINCT s.round_number) AS races
            FROM qualifying_results qr
            JOIN sessions s ON s.id = qr.session_id
            JOIN drivers d ON d.id = qr.driver_id
            LEFT JOIN constructors c ON c.id = qr.constructor_id
            WHERE s.year = :year
              {circuit_filter}
            GROUP BY d.driver_code, d.full_name, c.name
            ORDER BY score ASC
        """), params).fetchall()
    else:  # CONSISTENCY — lower std dev = better = lower rank number = better score
        circuit_filter = "AND s.circuit_id = :circuit" if circuit_id else ""
        params = {"year": season}
        if circuit_id:
            params["circuit"] = circuit_id
        rows = db.execute(text(f"""
            SELECT
                d.driver_code,
                d.full_name,
                c.name,
                STDDEV(l.lap_time_s) AS score,
                COUNT(DISTINCT s.round_number) AS races
            FROM laps l
            JOIN sessions s ON s.id = l.session_id
            JOIN drivers d ON d.id = l.driver_id
            LEFT JOIN constructors c ON c.id = d.constructor_id
            WHERE s.year = :year
              AND s.session_type = 'R'
              AND l.is_valid = TRUE
              AND l.lap_time_s IS NOT NULL
              {circuit_filter}
            GROUP BY d.driver_code, d.full_name, c.name
            HAVING STDDEV(l.lap_time_s) IS NOT NULL
            ORDER BY score ASC
        """), params).fetchall()

    decimals = 1 if metric == "RACE_PACE" else 3
    rankings = [
        DriverRankingEntry(
            rank=i + 1,
            driver_code=r[0],
            driver_name=r[1],
            constructor=r[2],
            score=round(float(r[3]), decimals) if r[3] is not None else 0.0,
            races_analyzed=int(r[4]),
        )
        for i, r in enumerate(rows)
    ]

    return DriverRankingsResponse(season=season, metric=metric, rankings=rankings)


def get_constructor_rankings(db: DBSession, season: int) -> ConstructorRankingsResponse:
    rows = db.execute(text("""
        SELECT
            c.name,
            c.nationality,
            SUM(rr.points) AS total_points,
            COUNT(DISTINCT s.round_number) AS races
        FROM race_results rr
        JOIN sessions s ON s.id = rr.session_id
        JOIN constructors c ON c.id = rr.constructor_id
        WHERE s.year = :year AND s.session_type = 'R'
        GROUP BY c.name, c.nationality
        ORDER BY total_points DESC
    """), {"year": season}).fetchall()

    rankings = [
        ConstructorRankingEntry(
            rank=i + 1,
            constructor_name=r[0],
            nationality=r[1],
            score=round(float(r[2]), 1) if r[2] is not None else 0.0,
            races_analyzed=int(r[3]),
        )
        for i, r in enumerate(rows)
    ]

    return ConstructorRankingsResponse(season=season, rankings=rankings)


def get_driver_stats(db: DBSession, driver_code: str) -> DriverStatsResponse:
    driver_row = db.execute(text("""
        SELECT d.driver_code, d.full_name, d.nationality, c.name
        FROM drivers d
        LEFT JOIN constructors c ON c.id = d.constructor_id
        WHERE d.driver_code = :code
    """), {"code": driver_code.upper()}).fetchone()

    if not driver_row:
        raise HTTPException(status_code=404, detail=f"Driver '{driver_code}' not found")

    stats_row = db.execute(text("""
        SELECT
            COUNT(DISTINCT ds.year)              AS seasons,
            COALESCE(SUM(ds.wins), 0)            AS total_wins,
            COALESCE(SUM(ds.points), 0)          AS total_points,
            MIN(ds.position)                     AS best_position
        FROM driver_standings ds
        JOIN drivers d ON d.id = ds.driver_id
        WHERE d.driver_code = :code
          AND ds.round_number = (
              SELECT MAX(ds2.round_number)
              FROM driver_standings ds2
              WHERE ds2.year = ds.year
          )
    """), {"code": driver_code.upper()}).fetchone()

    race_count_row = db.execute(text("""
        SELECT COUNT(DISTINCT rr.session_id)
        FROM race_results rr
        JOIN drivers d ON d.id = rr.driver_id
        WHERE d.driver_code = :code
    """), {"code": driver_code.upper()}).fetchone()

    lap_stats_row = db.execute(text("""
        SELECT AVG(l.lap_time_s), MIN(l.lap_time_s)
        FROM laps l
        JOIN drivers d ON d.id = l.driver_id
        WHERE d.driver_code = :code
          AND l.is_valid = TRUE
          AND l.lap_time_s IS NOT NULL
    """), {"code": driver_code.upper()}).fetchone()

    return DriverStatsResponse(
        driver_code=driver_row[0],
        full_name=driver_row[1],
        nationality=driver_row[2],
        constructor=driver_row[3],
        seasons_active=int(stats_row[0]) if stats_row and stats_row[0] else 0,
        total_races=int(race_count_row[0]) if race_count_row and race_count_row[0] else 0,
        total_wins=int(stats_row[1]) if stats_row and stats_row[1] else 0,
        total_points=float(stats_row[2]) if stats_row and stats_row[2] else 0.0,
        best_championship_position=int(stats_row[3]) if stats_row and stats_row[3] else None,
        avg_lap_time_s=round(float(lap_stats_row[0]), 3) if lap_stats_row and lap_stats_row[0] else None,
        best_lap_time_s=round(float(lap_stats_row[1]), 3) if lap_stats_row and lap_stats_row[1] else None,
    )
