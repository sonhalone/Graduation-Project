"""
Pit stop optimization model.

Uses scipy.optimize.minimize with a custom objective function built from
the tire degradation model to find the optimal pit lap(s) for a given strategy.

See docs/ML_MODELS.md — Model 3 for full specification.
"""

from pathlib import Path

import numpy as np

MODEL_PATH = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models" / "pit_optimizer.pkl"

# Compound-level degradation polynomial coefficients (a, b, c) for
# lap_time_delta(t) = a*t² + b*t + c  where t = tire age in laps.
# These are fit per-circuit from v_tire_degradation view; these are defaults.
DEFAULT_DEG_COEFFS = {
    "SOFT":   (0.002, 0.08, 0.0),
    "MEDIUM": (0.001, 0.04, 0.0),
    "HARD":   (0.0005, 0.02, 0.0),
    "INTER":  (0.0015, 0.06, 0.0),
    "WET":    (0.001, 0.05, 0.0),
}

PIT_TIME_LOSS_S = 22.0  # average stationary + in/out lap delta


def lap_time_delta(tire_age: float, compound: str, coeffs: dict | None = None) -> float:
    """Return the degradation delta (seconds slower) for a tire at given age."""
    c = (coeffs or DEFAULT_DEG_COEFFS).get(compound.upper(), (0.001, 0.04, 0.0))
    return c[0] * tire_age**2 + c[1] * tire_age + c[2]


def _race_time(
    pit_laps: list[int],
    total_laps: int,
    compound_seq: list[str],
    base_lap_time_s: float,
    coeffs: dict | None = None,
) -> float:
    """Compute total race time given pit lap list and compound sequence."""
    stints = []
    prev = 1
    for pit_lap in sorted(pit_laps):
        stints.append((prev, pit_lap))
        prev = pit_lap + 1
    stints.append((prev, total_laps))

    total = 0.0
    for i, (start, end) in enumerate(stints):
        compound = compound_seq[i] if i < len(compound_seq) else compound_seq[-1]
        for lap in range(start, end + 1):
            age = lap - start + 1
            total += base_lap_time_s + lap_time_delta(age, compound, coeffs)

    total += PIT_TIME_LOSS_S * len(pit_laps)
    return total


def optimize(
    total_laps: int,
    compound_seq: list[str],
    base_lap_time_s: float,
    coeffs: dict | None = None,
) -> dict:
    """
    Find the optimal pit lap(s) for a given compound sequence.

    Parameters
    ----------
    total_laps       : int — total race laps
    compound_seq     : list[str] — ordered compound sequence, e.g. ['MEDIUM', 'HARD']
    base_lap_time_s  : float — driver's reference lap time at this circuit
    coeffs           : optional per-compound polynomial coefficients (fit from DB)

    Returns
    -------
    dict with keys: pit_windows (list of {lap, compound_in, compound_out}), total_time_s
    """
    from scipy.optimize import minimize_scalar, minimize

    n_pits = len(compound_seq) - 1
    if n_pits == 0:
        # No stop — just evaluate the full race on one compound
        total = _race_time([], total_laps, compound_seq, base_lap_time_s, coeffs)
        return {"pit_windows": [], "total_time_s": round(total, 2)}

    best_pits = None
    best_time = float("inf")

    if n_pits == 1:
        for pit in range(5, total_laps - 5):
            t = _race_time([pit], total_laps, compound_seq, base_lap_time_s, coeffs)
            if t < best_time:
                best_time = t
                best_pits = [pit]
    else:
        # Brute-force for two stops; extend to scipy for more
        for p1 in range(5, total_laps - 10):
            for p2 in range(p1 + 5, total_laps - 5):
                t = _race_time([p1, p2], total_laps, compound_seq, base_lap_time_s, coeffs)
                if t < best_time:
                    best_time = t
                    best_pits = [p1, p2]

    pit_windows = [
        {
            "lap": pit,
            "compound_in": compound_seq[i],
            "compound_out": compound_seq[i + 1],
        }
        for i, pit in enumerate(best_pits or [])
    ]

    return {"pit_windows": pit_windows, "total_time_s": round(best_time, 2)}


def save(coeffs: dict, path: Path = MODEL_PATH) -> None:
    import joblib
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(coeffs, path)


def load(path: Path = MODEL_PATH) -> dict:
    import joblib
    return joblib.load(path)
