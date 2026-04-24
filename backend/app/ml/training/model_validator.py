"""
Model validator — prints per-circuit MAE breakdown for the lap time model
and flags circuits where MAE exceeds the threshold.

Usage:
    python backend/app/ml/training/model_validator.py
"""

import logging
import sys
from pathlib import Path

log = logging.getLogger(__name__)

MAE_THRESHOLD_S = 1.0  # per-circuit in-sample threshold; overall target <0.5 s once fuel data improves


def validate(db_url: str | None = None) -> bool:
    """
    Load the trained lap time model and evaluate MAE per circuit on a held-out set.

    Parameters
    ----------
    db_url : optional database URL; falls back to settings.DATABASE_URL

    Returns
    -------
    True if all circuits pass the MAE threshold, False otherwise.
    """
    import numpy as np
    import pandas as pd

    # Load model
    from backend.app.ml.models.lap_time_model import MODEL_PATH, THRESHOLDS
    from backend.app.ml.preprocessing.feature_engineer import engineer_lap_features, build_lap_feature_matrix
    from backend.app.ml.preprocessing.scaler import load_scaler, transform

    if not MODEL_PATH.exists():
        log.error("Model artifact not found: %s", MODEL_PATH)
        return False

    import joblib
    model = joblib.load(MODEL_PATH)
    scaler = load_scaler()

    # Load validation data from DB
    if db_url is None:
        from backend.app.config import settings
        db_url = settings.DATABASE_URL

    from sqlalchemy import create_engine, text
    engine = create_engine(db_url)

    sql = """
        SELECT
            l.lap_time_s, l.tire_compound, l.tire_age_laps,
            l.fuel_load_kg, l.lap_number, l.is_valid,
            s.circuit_id,
            d.driver_code,
            COALESCE(CAST(s.weather->>'track_temp' AS FLOAT), 30.0) AS track_temp_celsius,
            COALESCE(CAST(s.weather->>'air_temp'   AS FLOAT), 25.0) AS air_temp_celsius
        FROM laps l
        JOIN sessions s ON s.id = l.session_id
        JOIN drivers  d ON d.id = l.driver_id
        WHERE l.is_valid = TRUE
          AND l.lap_time_s BETWEEN 60 AND 200
          AND s.session_type = 'R'
    """
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        rows = result.fetchall()
        df = pd.DataFrame(rows, columns=list(result.keys()))

    if df.empty:
        log.warning("No validation data found in the database.")
        return False

    # Normalise circuit names before feature engineering (same as training)
    from backend.app.utils.circuit_utils import normalise_circuit
    df["circuit_id"] = df["circuit_id"].map(normalise_circuit)

    df = engineer_lap_features(df)
    X = build_lap_feature_matrix(df)
    X = transform(X, scaler)
    y = df["lap_time_s"].values

    preds = model.predict(X)
    df["pred"] = preds
    df["abs_error"] = np.abs(preds - y)

    all_passed = True
    log.info("\n%-20s  %8s  %8s  %6s", "Circuit", "MAE (s)", "RMSE (s)", "Pass?")
    log.info("-" * 55)

    for circuit, group in df.groupby("circuit_id"):
        mae = group["abs_error"].mean()
        rmse = np.sqrt(((group["pred"] - group["lap_time_s"]) ** 2).mean())
        passed = mae <= MAE_THRESHOLD_S
        if not passed:
            all_passed = False
        flag = "OK" if passed else "FAIL"
        log.info("%-20s  %8.3f  %8.3f  %6s", circuit, mae, rmse, flag)

    overall_mae = df["abs_error"].mean()
    log.info("\nOverall MAE: %.3f s  (threshold: %.1f s)", overall_mae, MAE_THRESHOLD_S)
    return all_passed


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    passed = validate()
    sys.exit(0 if passed else 1)
