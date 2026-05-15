import logging
from pathlib import Path

log = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models" / "strategy_classifier.pkl"

# Per-circuit tire stress relative to an average circuit (1.0).
# Derived from historical pit-stop frequency and tire-deg data.
_CIRCUIT_TIRE_STRESS: dict[str, float] = {
    "monaco": 0.50,        # near-zero overtaking → track position > fresh tyres
    "singapore": 0.65,     # street circuit, low speed, low deg
    "baku": 0.65,          # long straights + slow sector 1, low sustained load
    "hungaroring": 0.70,   # smooth surface, low-speed corners
    "spa": 0.70,           # fast but low lateral load on most corners
    "monza": 0.75,         # almost no cornering, minimal degradation
    "jeddah": 0.75,        # high speed but smooth, short stints uncommon
    "las_vegas": 0.75,     # cool night temps, low deg
    "albert_park": 0.80,   # smooth, often 1-stop
    "montreal": 0.80,      # stop-start, but moderate deg
    "yas_marina": 0.80,    # cool evening race, low deg
    "mexico_city": 0.80,   # high altitude keeps tyre temps lower
    "imola": 0.82,         # limited overtaking, 1-stop often viable
    "interlagos": 0.95,    # medium deg, safety-car-sensitive
    "bahrain": 1.00,       # abrasive surface, historically 2-stop
    "barcelona": 1.00,     # high-deg reference circuit
    "silverstone": 1.00,   # high-speed corners put lateral load on tyres
    "austin": 1.00,        # medium-high deg
    "suzuka": 1.00,        # demanding on rear tyres
    "shanghai": 1.00,      # medium deg
    "miami": 1.05,         # high-deg surface
    "spielberg": 1.10,     # short lap, many laps, high deg
    "zandvoort": 1.10,     # banked corners, high lateral load
    "lusail": 1.10,        # 2023 race was 3-stop due to extreme deg
}

# Multiplier on degradation pressure based on starting compound
_COMPOUND_DEG_FACTOR: dict[str, float] = {
    "SOFT": 1.50,
    "MEDIUM": 1.00,
    "HARD": 0.65,
    "INTER": 1.20,
    "WET": 0.90,
}

# Degradation pressure thresholds
_THRESHOLD_ONE_TWO = 0.90   # below → ONE_STOP
_THRESHOLD_TWO_THREE = 1.30  # below → TWO_STOP, above → THREE_STOP

# Normalisation baseline (average F1 race distance in laps)
_BASELINE_LAPS = 57.0
# Normalisation baseline for track temperature (°C)
_BASELINE_TEMP = 30.0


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
    circuit_id: str = "",
) -> str:
    """Return recommended strategy type: ONE_STOP | TWO_STOP | THREE_STOP.

    Uses a trained model when available; falls back to a physics-informed
    heuristic that accounts for circuit tire stress, compound degradation,
    race distance, and track temperature.
    """
    if _model is not None:
        try:
            import numpy as np
            features = [[total_laps, track_temp_c, fuel_load_kg]]
            return str(_model.predict(features)[0])
        except Exception as exc:
            log.warning("Strategy classifier failed: %s — using heuristic", exc)

    circuit_stress = _CIRCUIT_TIRE_STRESS.get(circuit_id, 1.0)
    compound_factor = _COMPOUND_DEG_FACTOR.get(starting_compound.upper(), 1.0)
    temp_factor = 1.0 + (track_temp_c - _BASELINE_TEMP) / 100.0

    # Composite degradation pressure score
    pressure = (total_laps / _BASELINE_LAPS) * circuit_stress * compound_factor * temp_factor

    if pressure < _THRESHOLD_ONE_TWO:
        return "ONE_STOP"
    if pressure < _THRESHOLD_TWO_THREE:
        return "TWO_STOP"
    return "THREE_STOP"
