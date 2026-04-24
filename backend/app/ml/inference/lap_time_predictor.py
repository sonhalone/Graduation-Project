import logging
from pathlib import Path

import numpy as np

log = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models" / "lap_time_model.pkl"

# Compound penalty offsets relative to MEDIUM (seconds)
_COMPOUND_OFFSET = {
    "SOFT": -0.8,
    "MEDIUM": 0.0,
    "HARD": 0.6,
    "INTER": 5.0,
    "WET": 10.0,
    "UNKNOWN": 0.0,
}


def _load_model():
    if not MODEL_PATH.exists():
        return None
    try:
        import joblib
        return joblib.load(MODEL_PATH)
    except Exception as exc:
        log.warning("Could not load lap_time_model.pkl: %s — using heuristic fallback", exc)
        return None


_model = _load_model()


def predict(
    driver_code: str,
    circuit_id: str,
    tire_compound: str,
    tire_age_laps: int,
    fuel_load_kg: float,
    track_temp_c: float,
    air_temp_c: float,
    lap_number: int,
    total_laps: int,
) -> dict:
    """Return predicted lap time and a ±confidence interval in seconds."""
    compound = tire_compound.upper()

    if _model is not None:
        features = np.array([[
            tire_age_laps,
            fuel_load_kg,
            track_temp_c,
            air_temp_c,
            lap_number,
            total_laps,
            _COMPOUND_OFFSET.get(compound, 0.0),
        ]])
        try:
            prediction = float(_model.predict(features)[0])
            ci = 0.5
            return {
                "predicted_lap_time_s": round(prediction, 3),
                "confidence_interval_low_s": round(prediction - ci, 3),
                "confidence_interval_high_s": round(prediction + ci, 3),
                "model_version": "xgboost_v1",
            }
        except Exception as exc:
            log.warning("Model inference failed: %s — using heuristic fallback", exc)

    # Heuristic fallback: base 90 s + adjustments
    base = 90.0
    base += _COMPOUND_OFFSET.get(compound, 0.0)
    base += tire_age_laps * 0.05          # ~0.05 s/lap degradation
    base += (fuel_load_kg / total_laps) * 0.03   # fuel effect
    base -= (track_temp_c - 30) * 0.01   # warmer track = faster

    ci = 1.2
    return {
        "predicted_lap_time_s": round(base, 3),
        "confidence_interval_low_s": round(base - ci, 3),
        "confidence_interval_high_s": round(base + ci, 3),
        "model_version": "heuristic_fallback",
    }
