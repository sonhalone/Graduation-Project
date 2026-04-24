"""
Gradient Boosting strategy classifier model definition.

Classifies the recommended race strategy (ONE_STOP / TWO_STOP / THREE_STOP)
given the current race state.

See docs/ML_MODELS.md — Model 2 for full feature and target documentation.
"""

from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parents[4] / "ml_models" / "trained_models" / "strategy_classifier.pkl"

# Label mapping
LABEL_MAP = {0: "ONE_STOP", 1: "TWO_STOP", 2: "THREE_STOP"}
INVERSE_LABEL_MAP = {v: k for k, v in LABEL_MAP.items()}

HYPERPARAMS = {
    "n_estimators": 200,
    "max_depth": 4,
    "learning_rate": 0.1,
    "subsample": 0.8,
    "random_state": 42,
}

THRESHOLDS = {
    "accuracy_min": 0.75,
    "f1_macro_min": 0.70,
}


def build_model():
    """Return an unfitted GradientBoostingClassifier."""
    from sklearn.ensemble import GradientBoostingClassifier

    return GradientBoostingClassifier(**HYPERPARAMS)


def train(X_train, y_train):
    """Fit and return the strategy classifier."""
    model = build_model()
    model.fit(X_train, y_train)
    return model


def save(model, path: Path = MODEL_PATH) -> None:
    import joblib
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)


def load(path: Path = MODEL_PATH):
    import joblib
    return joblib.load(path)
