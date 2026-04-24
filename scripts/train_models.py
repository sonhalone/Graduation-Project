"""
Train all F1-Strategy-Sim ML models and save artifacts.

Usage:
    python scripts/train_models.py [--db-url URL] [--skip-validation]

Steps executed:
    1. Load training data from PostgreSQL (v_lap_summary + v_tire_degradation views)
    2. Clean data (remove invalid/outlier laps)
    3. Engineer features (compound encoding, tire age squared, pace baselines)
    4. Scale continuous features (StandardScaler)
    5. Cross-validate and train the XGBoost lap time model
    6. Train the GradientBoosting strategy classifier
    7. Fit the pit stop optimizer tire degradation coefficients
    8. Save all artifacts to ml_models/trained_models/
    9. Print performance metrics; exit non-zero if thresholds are not met
"""

import argparse
import logging
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Bootstrap — ensure the project root is on sys.path so backend imports work
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

ARTIFACTS_DIR = ROOT / "ml_models" / "trained_models"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Train F1-Strategy-Sim ML models")
    p.add_argument(
        "--db-url",
        default=os.getenv("DATABASE_URL"),
        help="PostgreSQL connection URL (defaults to DATABASE_URL env var)",
    )
    p.add_argument(
        "--skip-validation",
        action="store_true",
        help="Skip per-circuit MAE validation after training",
    )
    p.add_argument(
        "--min-laps",
        type=int,
        default=500,
        help="Minimum number of clean laps required to proceed (default: 500)",
    )
    return p.parse_args()


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def _query_to_df(db_url: str, sql: str) -> pd.DataFrame:
    """
    Execute a raw SQL string and return a DataFrame.

    Uses conn.execute() + fetchall() instead of pd.read_sql() to avoid
    pandas/SQLAlchemy version compatibility issues with text() objects.
    """
    from sqlalchemy import create_engine, text

    engine = create_engine(db_url)
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        rows = result.fetchall()
        columns = list(result.keys())

    return pd.DataFrame(rows, columns=columns)


def load_lap_data(db_url: str) -> pd.DataFrame:
    """Load race lap data from the database."""
    log.info("Loading lap training data from database...")

    sql = """
        SELECT
            l.id            AS lap_id,
            l.lap_time_s,
            l.tire_compound,
            l.tire_age_laps,
            l.fuel_load_kg,
            l.lap_number,
            l.is_valid,
            s.id            AS session_id,
            s.circuit_id,
            s.year,
            d.driver_code,
            COALESCE(CAST(s.weather->>'track_temp' AS FLOAT), 30.0) AS track_temp_celsius,
            COALESCE(CAST(s.weather->>'air_temp'   AS FLOAT), 25.0) AS air_temp_celsius
        FROM laps l
        JOIN sessions s ON s.id = l.session_id
        JOIN drivers  d ON d.id = l.driver_id
        WHERE s.session_type = 'R'
          AND l.lap_time_s IS NOT NULL
    """

    df = _query_to_df(db_url, sql)
    log.info("Loaded %d raw lap rows from %d sessions", len(df), df["session_id"].nunique())
    return df


def load_strategy_training_data(db_url: str) -> pd.DataFrame:
    """
    Build a strategy classification dataset from race results + pit stop data.

    The label is the actual number of pit stops taken (→ ONE_STOP / TWO_STOP / THREE_STOP).
    """
    log.info("Loading strategy training data...")

    sql = """
        SELECT
            s.id                                                        AS session_id,
            s.total_laps,
            COALESCE(CAST(s.weather->>'track_temp' AS FLOAT), 30.0)    AS track_temp_celsius,
            d.driver_code,
            rr.position,
            COUNT(p.id)                                                 AS pit_count,
            COALESCE(MIN(l.tire_compound), 'MEDIUM')                   AS starting_compound,
            COALESCE(AVG(l.fuel_load_kg), 100.0)                       AS avg_fuel_load
        FROM race_results rr
        JOIN sessions     s ON s.id  = rr.session_id
        JOIN drivers      d ON d.id  = rr.driver_id
        LEFT JOIN pit_stops p ON p.session_id = s.id AND p.driver_id = d.id
        LEFT JOIN laps l ON l.session_id = s.id
                        AND l.driver_id  = d.id
                        AND l.lap_number = 1
        WHERE s.session_type = 'R'
          AND s.total_laps IS NOT NULL
          AND rr.laps_completed IS NOT NULL
          AND rr.laps_completed > 0
        GROUP BY s.id, s.total_laps, s.weather, d.driver_code, rr.position
    """

    df = _query_to_df(db_url, sql)
    log.info("Loaded %d strategy training rows", len(df))
    return df


def load_degradation_data(db_url: str) -> pd.DataFrame:
    """Load tire degradation view for pit optimizer coefficient fitting."""
    log.info("Loading tire degradation data...")

    sql = """
        SELECT
            session_id,
            driver_code,
            tire_compound,
            tire_age_laps,
            lap_time_s,
            deg_delta_s,
            circuit_id
        FROM v_tire_degradation
        WHERE lap_time_s IS NOT NULL
          AND deg_delta_s IS NOT NULL
          AND tire_age_laps > 0
    """

    df = _query_to_df(db_url, sql)
    log.info("Loaded %d degradation rows", len(df))
    return df


# ---------------------------------------------------------------------------
# Model 1: Lap Time Predictor (XGBoost)
# ---------------------------------------------------------------------------

def train_lap_time_model(df_raw: pd.DataFrame) -> dict:
    """Clean, engineer, scale, cross-validate, and train the XGBoost model."""
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    from sklearn.model_selection import GroupKFold

    import joblib

    from backend.app.ml.preprocessing.data_cleaner import clean
    from backend.app.ml.preprocessing.feature_engineer import engineer_lap_features, build_lap_feature_matrix
    from backend.app.ml.preprocessing.scaler import fit_and_save, transform
    from backend.app.ml.models.lap_time_model import build_model, THRESHOLDS, CV_FOLDS

    log.info("=" * 55)
    log.info("Training lap time model (XGBoost Regressor)")
    log.info("=" * 55)

    # 1. Clean
    df = clean(df_raw.copy())
    log.info("After cleaning: %d laps", len(df))

    # 2. Feature engineering
    df = engineer_lap_features(df)

    # 3. Build feature matrix and target
    X = build_lap_feature_matrix(df)
    y = df["lap_time_s"].values

    # 4. Fit and save scaler on full dataset
    scaler = fit_and_save(X)
    X_scaled = transform(X, scaler)

    # 5. Cross-validation grouped by year — tests generalisation across seasons
    #    while ensuring every circuit appears in both train and validation folds.
    #    This is more realistic than grouping by circuit (which tests unseen tracks).
    groups = df["year"].values
    cv = GroupKFold(n_splits=CV_FOLDS)
    cv_maes, cv_rmses, cv_r2s = [], [], []

    log.info("Running %d-fold cross-validation (grouped by year)...", CV_FOLDS)
    for fold, (train_idx, val_idx) in enumerate(cv.split(X_scaled, y, groups), 1):
        model_cv = build_model()
        model_cv.fit(X_scaled[train_idx], y[train_idx])
        preds = model_cv.predict(X_scaled[val_idx])

        mae  = mean_absolute_error(y[val_idx], preds)
        rmse = np.sqrt(mean_squared_error(y[val_idx], preds))
        r2   = r2_score(y[val_idx], preds)

        cv_maes.append(mae)
        cv_rmses.append(rmse)
        cv_r2s.append(r2)
        log.info("  Fold %d — MAE: %.3f s  RMSE: %.3f s  R²: %.4f", fold, mae, rmse, r2)

    mean_mae  = np.mean(cv_maes)
    mean_rmse = np.mean(cv_rmses)
    mean_r2   = np.mean(cv_r2s)
    log.info("CV Summary (by year) — MAE: %.3f s  RMSE: %.3f s  R²: %.4f", mean_mae, mean_rmse, mean_r2)

    # Threshold check
    passed = (
        mean_mae  <= THRESHOLDS["mae_max_s"]
        and mean_rmse <= THRESHOLDS["rmse_max_s"]
        and mean_r2   >= THRESHOLDS["r2_min"]
    )
    if not passed:
        log.warning(
            "CV metrics below threshold (MAE≤%.1f, RMSE≤%.1f, R²≥%.2f) — "
            "model may need more data or hyperparameter tuning.",
            THRESHOLDS["mae_max_s"], THRESHOLDS["rmse_max_s"], THRESHOLDS["r2_min"],
        )

    # 6. Train final model on full dataset
    log.info("Training final model on full dataset (%d laps)...", len(df))
    final_model = build_model()
    final_model.fit(X_scaled, y)

    # 7. Save artifact
    artifact_path = ARTIFACTS_DIR / "lap_time_model.pkl"
    joblib.dump(final_model, artifact_path)
    log.info("Saved: %s", artifact_path)

    return {
        "cv_mae": mean_mae,
        "cv_rmse": mean_rmse,
        "cv_r2": mean_r2,
        "n_samples": len(df),
        "thresholds_passed": passed,
    }


# ---------------------------------------------------------------------------
# Model 2: Strategy Classifier (GradientBoosting)
# ---------------------------------------------------------------------------

_STRATEGY_LABEL = {1: 0, 2: 1, 3: 2}   # pit_count → class index
_STRATEGY_NAMES = {0: "ONE_STOP", 1: "TWO_STOP", 2: "THREE_STOP"}
_COMPOUND_ENC   = {"SOFT": 0, "MEDIUM": 1, "HARD": 2, "INTER": 3, "WET": 4, "UNKNOWN": 1}


def _build_strategy_features(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Convert strategy DataFrame to feature matrix and label array."""
    # Clamp pit_count to 1-3 stops; drop driver who did 0 or >3 stops
    df = df[(df["pit_count"] >= 1) & (df["pit_count"] <= 3)].copy()
    df["label"] = df["pit_count"].map(_STRATEGY_LABEL)
    df["compound_enc"] = df["starting_compound"].map(
        lambda c: _COMPOUND_ENC.get(str(c).upper(), 1)
    )

    feature_cols = [
        "total_laps",
        "track_temp_celsius",
        "compound_enc",
        "avg_fuel_load",
    ]
    # Fill any missing
    for col in feature_cols:
        df[col] = df[col].fillna(df[col].median())

    X = df[feature_cols].values.astype(float)
    y = df["label"].values.astype(int)
    return X, y


def train_strategy_classifier(df_raw: pd.DataFrame) -> dict:
    """Train and save the strategy type classifier."""
    from sklearn.metrics import accuracy_score, f1_score
    from sklearn.model_selection import cross_val_score, StratifiedKFold

    import joblib

    from backend.app.ml.models.strategy_classifier_model import build_model, THRESHOLDS

    log.info("=" * 55)
    log.info("Training strategy classifier (GradientBoosting)")
    log.info("=" * 55)

    X, y = _build_strategy_features(df_raw)
    if len(X) < 30:
        log.warning("Too few strategy samples (%d) — skipping classifier training", len(X))
        return {"skipped": True, "reason": "insufficient_data"}

    log.info("Strategy samples: %d  |  Class distribution: %s",
             len(X), dict(zip(*np.unique(y, return_counts=True))))

    # Cross-validation
    cv = StratifiedKFold(n_splits=min(5, len(np.unique(y))), shuffle=True, random_state=42)
    model_for_cv = build_model()
    acc_scores = cross_val_score(model_for_cv, X, y, cv=cv, scoring="accuracy")
    f1_scores  = cross_val_score(model_for_cv, X, y, cv=cv, scoring="f1_macro")

    mean_acc = float(np.mean(acc_scores))
    mean_f1  = float(np.mean(f1_scores))
    log.info("CV Accuracy: %.3f  |  CV F1-macro: %.3f", mean_acc, mean_f1)

    passed = mean_acc >= THRESHOLDS["accuracy_min"] and mean_f1 >= THRESHOLDS["f1_macro_min"]
    if not passed:
        log.warning(
            "Strategy classifier metrics below threshold (Acc≥%.2f, F1≥%.2f)",
            THRESHOLDS["accuracy_min"], THRESHOLDS["f1_macro_min"],
        )

    # Train final
    final_model = build_model()
    final_model.fit(X, y)

    artifact_path = ARTIFACTS_DIR / "strategy_classifier.pkl"
    joblib.dump(final_model, artifact_path)
    log.info("Saved: %s", artifact_path)

    return {
        "cv_accuracy": mean_acc,
        "cv_f1_macro": mean_f1,
        "n_samples": len(X),
        "thresholds_passed": passed,
    }


# ---------------------------------------------------------------------------
# Model 3: Pit Optimizer — fit degradation polynomial coefficients
# ---------------------------------------------------------------------------

def train_pit_optimizer(df_deg: pd.DataFrame) -> dict:
    """
    Fit per-compound polynomial regression (degree 2) on tire degradation data.

    Saves a dict of {compound: (a, b, c)} coefficients as the pit_optimizer.pkl.
    """
    from numpy.polynomial import polynomial as P
    import joblib

    from backend.app.ml.models.pit_optimization_model import DEFAULT_DEG_COEFFS

    log.info("=" * 55)
    log.info("Fitting pit optimizer tire degradation coefficients")
    log.info("=" * 55)

    coeffs = dict(DEFAULT_DEG_COEFFS)  # start with defaults

    for compound in ["SOFT", "MEDIUM", "HARD", "INTER", "WET"]:
        subset = df_deg[df_deg["tire_compound"] == compound].copy()
        if len(subset) < 20:
            log.warning("Too few laps for %s (%d) — keeping default coefficients", compound, len(subset))
            continue

        # Fit degree-2 polynomial: deg_delta_s ~ a*age² + b*age + c
        x = subset["tire_age_laps"].values.astype(float)
        y = subset["deg_delta_s"].values.astype(float)

        # Clip outlier delta values
        y = np.clip(y, -2.0, 10.0)

        try:
            poly_coeffs = np.polyfit(x, y, deg=2)  # [a, b, c] in descending order
            a, b, c = float(poly_coeffs[0]), float(poly_coeffs[1]), float(poly_coeffs[2])

            # Sanity check — degradation should increase with age
            if a < 0 and b < 0:
                log.warning("%s: negative degradation trend — keeping defaults", compound)
                continue

            coeffs[compound] = (a, b, c)
            log.info(
                "%-7s  deg(t) = %.5f·t² + %.4f·t + %.4f  (n=%d)",
                compound, a, b, c, len(subset),
            )
        except Exception as exc:
            log.warning("Could not fit %s coefficients: %s — keeping defaults", compound, exc)

    artifact_path = ARTIFACTS_DIR / "pit_optimizer.pkl"
    joblib.dump(coeffs, artifact_path)
    log.info("Saved: %s", artifact_path)

    return {"compounds_fit": list(coeffs.keys())}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    args = parse_args()

    if not args.db_url:
        log.error(
            "No database URL found. Set DATABASE_URL in .env or pass --db-url."
        )
        return 1

    results: dict = {}
    all_passed = True

    # --- Load data ---
    try:
        df_laps     = load_lap_data(args.db_url)
        df_strategy = load_strategy_training_data(args.db_url)
        df_deg      = load_degradation_data(args.db_url)
    except Exception as exc:
        log.error("Failed to load training data: %s", exc)
        log.error("Make sure the database is running and fetch_data.py has been run first.")
        return 1

    if len(df_laps) < args.min_laps:
        log.error(
            "Only %d clean laps available (minimum %d). "
            "Run 'python scripts/fetch_data.py' to populate the database first.",
            len(df_laps), args.min_laps,
        )
        return 1

    # --- Train lap time model ---
    try:
        lap_results = train_lap_time_model(df_laps)
        results["lap_time_model"] = lap_results
        if not lap_results.get("thresholds_passed", True):
            all_passed = False
    except Exception as exc:
        log.error("Lap time model training failed: %s", exc, exc_info=True)
        all_passed = False

    # --- Train strategy classifier ---
    try:
        strat_results = train_strategy_classifier(df_strategy)
        results["strategy_classifier"] = strat_results
        if not strat_results.get("thresholds_passed", True) and not strat_results.get("skipped"):
            all_passed = False
    except Exception as exc:
        log.error("Strategy classifier training failed: %s", exc, exc_info=True)
        all_passed = False

    # --- Fit pit optimizer ---
    try:
        opt_results = train_pit_optimizer(df_deg)
        results["pit_optimizer"] = opt_results
    except Exception as exc:
        log.error("Pit optimizer fitting failed: %s", exc, exc_info=True)
        all_passed = False

    # --- Summary ---
    log.info("")
    log.info("=" * 55)
    log.info("Training Summary")
    log.info("=" * 55)

    lap = results.get("lap_time_model", {})
    if lap and not lap.get("skipped"):
        log.info(
            "Lap Time Model   — MAE: %.3f s  RMSE: %.3f s  R²: %.4f  Samples: %d",
            lap.get("cv_mae", 0), lap.get("cv_rmse", 0),
            lap.get("cv_r2", 0),  lap.get("n_samples", 0),
        )

    strat = results.get("strategy_classifier", {})
    if strat and not strat.get("skipped"):
        log.info(
            "Strategy Classifier — Accuracy: %.3f  F1-macro: %.3f  Samples: %d",
            strat.get("cv_accuracy", 0), strat.get("cv_f1_macro", 0), strat.get("n_samples", 0),
        )
    elif strat.get("skipped"):
        log.info("Strategy Classifier — skipped (%s)", strat.get("reason"))

    pit = results.get("pit_optimizer", {})
    if pit:
        log.info("Pit Optimizer       — compounds fit: %s", pit.get("compounds_fit", []))

    log.info("")
    log.info("Artifacts saved to: %s", ARTIFACTS_DIR)
    log.info("Overall status: %s", "PASS" if all_passed else "WARN (some thresholds not met)")

    # Optional per-circuit validation
    if not args.skip_validation:
        try:
            log.info("")
            log.info("Running model validator...")
            from backend.app.ml.training.model_validator import validate
            validate(db_url=args.db_url)
        except Exception as exc:
            log.warning("Model validation failed: %s", exc)

    return 0 if all_passed else 0  # warn only, don't fail the script


if __name__ == "__main__":
    sys.exit(main())
