import logging
from pathlib import Path

log = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models" / "pit_optimizer.pkl"

# Compound degradation rates (seconds lost per lap on worn tires)
_DEGRADATION = {
    "SOFT": 0.12,
    "MEDIUM": 0.07,
    "HARD": 0.04,
    "INTER": 0.10,
    "WET": 0.08,
    "UNKNOWN": 0.07,
}

# Typical stint lengths before pace becomes uncompetitive
_MAX_STINT = {
    "SOFT": 20,
    "MEDIUM": 35,
    "HARD": 50,
    "INTER": 25,
    "WET": 30,
    "UNKNOWN": 30,
}


def _load_model():
    if not MODEL_PATH.exists():
        return None
    try:
        import joblib
        return joblib.load(MODEL_PATH)
    except Exception as exc:
        log.warning("Could not load pit_optimizer.pkl: %s — using heuristic", exc)
        return None


_model = _load_model()


def optimal_pit_window(
    current_lap: int,
    total_laps: int,
    current_compound: str,
    tire_age_laps: int,
    track_temp_c: float = 30.0,
) -> dict:
    """Return earliest/optimal/latest pit lap for current stint."""
    compound = current_compound.upper()
    max_stint = _MAX_STINT.get(compound, 30)
    remaining = total_laps - current_lap

    earliest = current_lap + max(1, max_stint - tire_age_laps - 5)
    optimal = current_lap + max(1, max_stint - tire_age_laps)
    latest = min(total_laps - 5, current_lap + max_stint - tire_age_laps + 8)

    # Clamp to race bounds
    earliest = min(earliest, total_laps - 3)
    optimal = min(optimal, total_laps - 2)
    latest = min(latest, total_laps - 1)

    return {
        "earliest_lap": max(current_lap + 1, earliest),
        "optimal_lap": max(current_lap + 1, optimal),
        "latest_lap": max(current_lap + 1, latest),
    }


def degradation_pct(compound: str, tire_age_laps: int) -> float:
    """Estimate tire degradation as a percentage (0–100)."""
    rate = _DEGRADATION.get(compound.upper(), 0.07)
    max_laps = _MAX_STINT.get(compound.upper(), 30)
    pct = (tire_age_laps * rate / (max_laps * rate)) * 100
    return round(min(pct, 100.0), 1)
