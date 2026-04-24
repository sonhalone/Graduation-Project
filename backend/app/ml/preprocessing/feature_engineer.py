"""
Feature engineering step for the ML training pipeline.

Transforms raw lap data into the feature vector expected by the XGBoost
lap time model and the strategy classifier.
"""

import logging

import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

# One-hot encoding for tire compounds
COMPOUND_ENCODING = {
    "SOFT": 0,
    "MEDIUM": 1,
    "HARD": 2,
    "INTER": 3,
    "WET": 4,
}

# Feature column order expected by the trained model
LAP_TIME_FEATURE_COLS = [
    "tire_compound_enc",
    "tire_age_laps",
    "tire_age_sq",
    "fuel_load_kg",
    "track_temp_celsius",
    "air_temp_celsius",
    "lap_number",
    "driver_pace_baseline",
    "circuit_base_time_s",
]

STRATEGY_FEATURE_COLS = [
    "current_lap",
    "total_laps",
    "current_compound_enc",
    "tire_age_laps",
    "position",
    "gap_ahead_s",
    "gap_behind_s",
    "track_temp_celsius",
    "safety_car_prob",
]


def engineer_lap_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add engineered columns to a cleaned lap DataFrame for lap time prediction.

    Required input columns:
        tire_compound, tire_age_laps, fuel_load_kg, track_temp_celsius,
        air_temp_celsius (optional), lap_number, session_id, driver_code,
        circuit_id, lap_time_s (target — kept in output).

    Returns the DataFrame with added feature columns.
    """
    df = df.copy()

    # Encode compound
    df["tire_compound_enc"] = df["tire_compound"].map(COMPOUND_ENCODING).fillna(1).astype(int)

    # Quadratic tire age — captures degradation curve
    df["tire_age_sq"] = df["tire_age_laps"] ** 2

    # Fill optional columns
    if "air_temp_celsius" not in df.columns:
        df["air_temp_celsius"] = 25.0
    df["air_temp_celsius"] = df["air_temp_celsius"].fillna(25.0)

    if "fuel_load_kg" not in df.columns:
        df["fuel_load_kg"] = 80.0
    df["fuel_load_kg"] = df["fuel_load_kg"].fillna(80.0)

    # Driver pace baseline — median clean-air time per driver per circuit
    if "driver_code" in df.columns and "circuit_id" in df.columns:
        baseline = (
            df.groupby(["driver_code", "circuit_id"])["lap_time_s"]
            .transform("median")
        )
        df["driver_pace_baseline"] = baseline
    else:
        df["driver_pace_baseline"] = df["lap_time_s"].median()

    # Circuit base time — median across all drivers for the circuit
    if "circuit_id" in df.columns:
        circuit_base = df.groupby("circuit_id")["lap_time_s"].transform("median")
        df["circuit_base_time_s"] = circuit_base
    else:
        df["circuit_base_time_s"] = df["lap_time_s"].median()

    log.debug("feature_engineer: added %d engineered columns", len(LAP_TIME_FEATURE_COLS))
    return df


def build_lap_feature_matrix(df: pd.DataFrame) -> np.ndarray:
    """Return a 2-D numpy array in the column order expected by the lap time model."""
    return df[LAP_TIME_FEATURE_COLS].values.astype(float)


def encode_strategy_features(
    current_lap: int,
    total_laps: int,
    current_compound: str,
    tire_age_laps: int,
    position: int = 10,
    gap_ahead_s: float = 5.0,
    gap_behind_s: float = 5.0,
    track_temp_celsius: float = 30.0,
    safety_car_prob: float = 0.1,
) -> np.ndarray:
    """Build a single feature vector for the strategy classifier."""
    compound_enc = COMPOUND_ENCODING.get(current_compound.upper(), 1)
    return np.array([[
        current_lap,
        total_laps,
        compound_enc,
        tire_age_laps,
        position,
        gap_ahead_s,
        gap_behind_s,
        track_temp_celsius,
        safety_car_prob,
    ]], dtype=float)
