"""
Model loader — loads all ML artifacts once at application startup.

Usage (called from lifespan in main.py):
    from backend.app.ml.inference.model_loader import load_all_models

Loaded models are stored as module-level singletons and imported
by the per-model inference wrappers (lap_time_predictor, strategy_classifier,
pit_optimizer).
"""

import logging
from pathlib import Path

log = logging.getLogger(__name__)

_MODELS_DIR = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models"

_ARTIFACTS = {
    "lap_time_model":      _MODELS_DIR / "lap_time_model.pkl",
    "strategy_classifier": _MODELS_DIR / "strategy_classifier.pkl",
    "pit_optimizer":       _MODELS_DIR / "pit_optimizer.pkl",
    "scaler":              _MODELS_DIR / "scaler.pkl",
}

# Populated by load_all_models()
_loaded: dict = {}


def load_all_models() -> dict:
    """
    Load all .pkl artifacts from disk into memory.

    Returns a dict mapping artifact name → loaded object.
    Missing files are skipped with a warning; inference wrappers fall back
    to heuristics when their model is absent.
    """
    try:
        import joblib
    except ImportError:
        log.error("joblib not installed — cannot load model artifacts")
        return {}

    for name, path in _ARTIFACTS.items():
        if not path.exists():
            log.warning("Model artifact not found: %s (run scripts/train_models.py)", path.name)
            continue
        try:
            _loaded[name] = joblib.load(path)
            log.info("Loaded model artifact: %s", path.name)
        except Exception as exc:
            log.error("Failed to load %s: %s", path.name, exc)

    log.info(
        "Model loader complete — %d/%d artifacts loaded: %s",
        len(_loaded),
        len(_ARTIFACTS),
        list(_loaded.keys()),
    )
    return _loaded


def get(name: str):
    """Return a loaded model by name, or None if not available."""
    return _loaded.get(name)
