VALID_COMPOUNDS = {"SOFT", "MEDIUM", "HARD", "INTER", "WET", "UNKNOWN"}

# Pace delta relative to MEDIUM (seconds per lap, positive = slower)
COMPOUND_PACE_DELTA = {
    "SOFT": -0.8,
    "MEDIUM": 0.0,
    "HARD": 0.6,
    "INTER": 5.0,
    "WET": 10.0,
    "UNKNOWN": 0.0,
}

# Degradation rate (seconds lost per additional lap on this compound)
COMPOUND_DEGRADATION_RATE = {
    "SOFT": 0.12,
    "MEDIUM": 0.07,
    "HARD": 0.04,
    "INTER": 0.10,
    "WET": 0.08,
    "UNKNOWN": 0.07,
}


def normalise_compound(raw: str) -> str:
    mapping = {
        "SOFT": "SOFT",
        "MEDIUM": "MEDIUM",
        "HARD": "HARD",
        "INTERMEDIATE": "INTER",
        "INTER": "INTER",
        "WET": "WET",
        "HYPERSOFT": "SOFT",
        "ULTRASOFT": "SOFT",
        "SUPERSOFT": "SOFT",
        "SUPERHARD": "HARD",
    }
    return mapping.get(raw.upper(), "UNKNOWN")


def pace_at_age(compound: str, tire_age_laps: int, base_lap_time_s: float) -> float:
    """Estimate lap time for a tire at a given age."""
    c = compound.upper()
    delta = COMPOUND_PACE_DELTA.get(c, 0.0)
    degradation = COMPOUND_DEGRADATION_RATE.get(c, 0.07) * tire_age_laps
    return base_lap_time_s + delta + degradation
