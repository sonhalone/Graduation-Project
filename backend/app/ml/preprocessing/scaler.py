"""
Feature scaling step for the ML training pipeline.

Wraps scikit-learn StandardScaler with helpers to fit on training data
and transform both training and inference inputs consistently.
"""

import logging
from pathlib import Path

import numpy as np

log = logging.getLogger(__name__)

_SCALER_PATH = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models" / "scaler.pkl"


def fit_and_save(X_train: np.ndarray) -> "StandardScaler":  # type: ignore[name-defined]
    """Fit a StandardScaler on training features and persist it to disk."""
    from sklearn.preprocessing import StandardScaler
    import joblib

    scaler = StandardScaler()
    scaler.fit(X_train)
    _SCALER_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(scaler, _SCALER_PATH)
    log.info("Scaler saved to %s", _SCALER_PATH)
    return scaler


def load_scaler():
    """Load the persisted scaler. Returns None if the file does not exist."""
    if not _SCALER_PATH.exists():
        log.warning("scaler.pkl not found at %s — features will not be scaled", _SCALER_PATH)
        return None
    try:
        import joblib
        return joblib.load(_SCALER_PATH)
    except Exception as exc:
        log.warning("Could not load scaler: %s", exc)
        return None


def transform(X: np.ndarray, scaler=None) -> np.ndarray:
    """
    Scale a feature matrix using the provided scaler.

    If scaler is None, returns the input unchanged (graceful fallback).
    """
    if scaler is None:
        return X
    return scaler.transform(X)
