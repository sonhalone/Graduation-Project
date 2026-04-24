import logging
from pathlib import Path

log = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models" / "strategy_classifier.pkl"

# Heuristic: race length thresholds for strategy type recommendation
_STRATEGY_RULES = [
    (45, "ONE_STOP"),
    (60, "TWO_STOP"),
    (999, "THREE_STOP"),
]


def _load_model():
    if not MODEL_PATH.exists():
        return None
    try:
        import joblib
        return joblib.load(MODEL_PATH)
    except Exception as exc:
        log.warning("Could not load strategy_classifier.pkl: %s — using heuristic", exc)
        return None


_model = _load_model()


def classify(
    total_laps: int,
    track_temp_c: float,
    starting_compound: str,
    fuel_load_kg: float,
) -> str:
    """Return recommended strategy type: ONE_STOP | TWO_STOP | THREE_STOP."""
    if _model is not None:
        try:
            import numpy as np
            features = [[total_laps, track_temp_c, fuel_load_kg]]
            return str(_model.predict(features)[0])
        except Exception as exc:
            log.warning("Strategy classifier failed: %s — using heuristic", exc)

    for threshold, strategy in _STRATEGY_RULES:
        if total_laps <= threshold:
            return strategy
    return "TWO_STOP"
