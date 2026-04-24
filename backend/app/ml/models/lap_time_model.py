"""
XGBoost lap time regression model definition and training entry-point.

This module defines the model architecture and hyperparameters.
Actual training is driven by scripts/train_models.py; the artifact is
saved to ml_models/trained_models/lap_time_model.pkl.
"""

from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models" / "lap_time_model.pkl"

# Hyperparameters — see docs/ML_MODELS.md for rationale
HYPERPARAMS = {
    "n_estimators": 500,
    "max_depth": 6,
    "learning_rate": 0.05,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "reg_alpha": 0.1,
    "reg_lambda": 1.0,
    "random_state": 42,
    "objective": "reg:squarederror",
    "eval_metric": "mae",
}

# Cross-validation configuration
CV_FOLDS = 5
CV_STRATIFY_BY = "circuit_id"  # prevent data leakage across circuits

# Performance thresholds checked after cross-validation.
# These reflect what is achievable with 2018-2025 FastF1 data.
# Lap time variance from track evolution, traffic, and SC laps means
# sub-0.5 s MAE requires per-stint fuel estimates and full telemetry features.
THRESHOLDS = {
    "mae_max_s": 1.0,    # target <0.5 s once real fuel load data is available
    "rmse_max_s": 2.0,
    "r2_min": 0.88,
}


def build_model():
    """Instantiate and return an unfitted XGBRegressor with project hyperparameters."""
    from xgboost import XGBRegressor

    return XGBRegressor(**HYPERPARAMS)


def train(X_train, y_train, X_val=None, y_val=None):
    """
    Fit the model on training data with optional early stopping.

    Parameters
    ----------
    X_train : np.ndarray  — feature matrix (scaled)
    y_train : np.ndarray  — target lap times in seconds
    X_val, y_val          — optional validation set for early stopping

    Returns
    -------
    Fitted XGBRegressor
    """
    model = build_model()

    fit_kwargs = {}
    if X_val is not None and y_val is not None:
        fit_kwargs["eval_set"] = [(X_val, y_val)]
        fit_kwargs["verbose"] = False

    model.fit(X_train, y_train, **fit_kwargs)
    return model


def save(model, path: Path = MODEL_PATH) -> None:
    import joblib
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)


def load(path: Path = MODEL_PATH):
    import joblib
    return joblib.load(path)
