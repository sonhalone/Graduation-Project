from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session as DBSession

from backend.app.ml.inference import strategy_classifier
from backend.app.schemas.strategy import (
    StintSchema,
    StrategyComparisonItem,
    StrategyComparisonResponse,
    StrategyOption,
    StrategySimulateRequest,
    StrategySimulateResponse,
)
from backend.app.utils.tire_utils import COMPOUND_PACE_DELTA, COMPOUND_DEGRADATION_RATE

# Average pit stop loss (stationary + in/out lap delta) in seconds
PIT_STOP_LOSS_S = 22.0

# Strategy definitions: list of compound sequences
_STRATEGIES = {
    "ONE_STOP": [("MEDIUM", "HARD"), ("SOFT", "HARD"), ("MEDIUM", "MEDIUM")],
    "TWO_STOP": [("SOFT", "MEDIUM", "HARD"), ("MEDIUM", "SOFT", "HARD"), ("SOFT", "HARD", "MEDIUM")],
    "THREE_STOP": [("SOFT", "SOFT", "MEDIUM", "HARD")],
}


def _avg_lap_time(compound: str, stint_laps: int, base_time_s: float) -> float:
    delta = COMPOUND_PACE_DELTA.get(compound, 0.0)
    deg_rate = COMPOUND_DEGRADATION_RATE.get(compound, 0.07)
    # Average degradation over the stint
    avg_deg = deg_rate * (stint_laps / 2)
    return base_time_s + delta + avg_deg


def _build_strategy_option(
    strategy_type: str,
    compound_seq: list[str],
    total_laps: int,
    base_time_s: float,
    recommended: bool,
) -> StrategyOption:
    n_stints = len(compound_seq)
    stint_length = total_laps // n_stints
    remainder = total_laps % n_stints

    stints = []
    lap_cursor = 1
    total_race_time = 0.0

    for i, compound in enumerate(compound_seq):
        laps = stint_length + (1 if i == n_stints - 1 else 0) + (remainder if i == n_stints - 1 else 0)
        avg = _avg_lap_time(compound, laps, base_time_s)
        total_s = avg * laps
        stints.append(StintSchema(
            stint_number=i + 1,
            compound=compound,
            start_lap=lap_cursor,
            end_lap=lap_cursor + laps - 1,
            laps=laps,
            avg_lap_time_s=round(avg, 3),
            total_time_s=round(total_s, 3),
        ))
        total_race_time += total_s
        lap_cursor += laps

    n_pits = n_stints - 1
    total_pit_time = PIT_STOP_LOSS_S * n_pits
    total_race_time += total_pit_time
    pit_laps = [stints[i].end_lap for i in range(n_pits)]

    return StrategyOption(
        strategy_type=strategy_type,
        pit_laps=pit_laps,
        stints=stints,
        total_race_time_s=round(total_race_time, 3),
        total_pit_time_s=round(total_pit_time, 3),
        recommended=recommended,
    )


def _get_base_lap_time(db: DBSession, driver_code: str, circuit_id: str) -> float:
    """Pull median clean lap time across all historical seasons for this driver/circuit, fall back to 90 s."""
    row = db.execute(text("""
        SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY l.lap_time_s) AS median_time
        FROM laps l
        JOIN sessions s ON s.id = l.session_id
        JOIN drivers d ON d.id = l.driver_id
        WHERE d.driver_code = :code
          AND s.circuit_id = :circuit
          AND s.session_type = 'R'
          AND l.is_valid = TRUE
          AND l.lap_time_s IS NOT NULL
          AND l.lap_time_s BETWEEN 60 AND 200
    """), {"code": driver_code, "circuit": circuit_id}).fetchone()

    if row and row[0]:
        return float(row[0])
    return 90.0


def simulate(db: DBSession, req: StrategySimulateRequest) -> StrategySimulateResponse:
    recommended_type = strategy_classifier.classify(
        total_laps=req.total_laps,
        track_temp_c=req.track_temp_c,
        starting_compound=req.starting_compound,
        fuel_load_kg=req.fuel_load_kg,
        circuit_id=req.circuit_id,
    )

    base_time = _get_base_lap_time(db, req.driver_code, req.circuit_id)

    options: list[StrategyOption] = []
    for strategy_type, compound_sequences in _STRATEGIES.items():
        # Pick the sequence whose first compound matches the user's starting compound;
        # fall back to the first sequence and substitute the first stint.
        matched = next(
            (seq for seq in compound_sequences if seq[0] == req.starting_compound),
            None,
        )
        if matched:
            compound_seq = list(matched)
        else:
            compound_seq = [req.starting_compound] + list(compound_sequences[0][1:])

        is_recommended = strategy_type == recommended_type
        options.append(_build_strategy_option(
            strategy_type=strategy_type,
            compound_seq=compound_seq,
            total_laps=req.total_laps,
            base_time_s=base_time,
            recommended=is_recommended,
        ))

    # Sort by total race time so frontend gets them ranked
    options.sort(key=lambda o: o.total_race_time_s)

    return StrategySimulateResponse(
        driver_code=req.driver_code,
        circuit_id=req.circuit_id,
        strategies=options,
        recommended_strategy=recommended_type,
    )


def compare_strategies(
    db: DBSession,
    session_id: int,
    driver_code: str,
    strategy_names: list[str],
) -> StrategyComparisonResponse:
    """Compare multiple strategy types for a given session and driver."""
    valid = set(_STRATEGIES.keys())
    invalid = [s for s in strategy_names if s.upper() not in valid]
    if invalid:
        raise HTTPException(status_code=400, detail=f"Unknown strategy types: {invalid}. Valid: {list(valid)}")

    session_row = db.execute(
        text("SELECT year, circuit_id FROM sessions WHERE id = :sid"),
        {"sid": session_id},
    ).fetchone()
    if not session_row:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    year, circuit_id = session_row[0], session_row[1]
    base_time = _get_base_lap_time(db, driver_code, circuit_id, year)

    # Use total_laps from session if available, else default 57
    laps_row = db.execute(
        text("SELECT total_laps FROM sessions WHERE id = :sid"),
        {"sid": session_id},
    ).fetchone()
    total_laps = int(laps_row[0]) if laps_row and laps_row[0] else 57

    options = []
    for name in strategy_names:
        stype = name.upper()
        seq = _STRATEGIES[stype][0]
        opt = _build_strategy_option(stype, list(seq), total_laps, base_time, recommended=False)
        options.append(opt)

    if options:
        best_time = min(o.total_race_time_s for o in options)
    else:
        best_time = 0.0

    items = [
        StrategyComparisonItem(
            strategy_type=o.strategy_type,
            total_race_time_s=o.total_race_time_s,
            delta_s=round(o.total_race_time_s - best_time, 3),
            pit_laps=o.pit_laps,
            recommended=(o.total_race_time_s == best_time),
        )
        for o in options
    ]
    items.sort(key=lambda x: x.total_race_time_s)

    return StrategyComparisonResponse(
        session_id=session_id,
        driver_code=driver_code.upper(),
        strategies=items,
    )
