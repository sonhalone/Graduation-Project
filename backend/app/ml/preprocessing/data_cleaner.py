"""
Data cleaning step for the ML training pipeline.

Removes invalid laps, outliers, and pit-in/out laps from raw FastF1 data
before feature engineering.
"""

import logging

import numpy as np
import pandas as pd

from backend.app.utils.circuit_utils import normalise_circuit

log = logging.getLogger(__name__)

# Absolute bounds for a plausible F1 lap time (seconds)
_MIN_LAP_S = 60.0
_MAX_LAP_S = 200.0

# Laps more than this many standard deviations from the session median are dropped
_OUTLIER_SD = 2.0


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean a raw lap DataFrame fetched from FastF1 / the database.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain at minimum: lap_time_s, is_valid, tire_compound, tire_age_laps.

    Returns
    -------
    pd.DataFrame
        Cleaned subset of the input frame.
    """
    n_before = len(df)

    # 0. Normalise circuit IDs (e.g. "monaco" → "monaco_grand_prix")
    if "circuit_id" in df.columns:
        df["circuit_id"] = df["circuit_id"].map(normalise_circuit)

    # 1. Drop rows flagged invalid (track limits, yellow flag, pit in/out, etc.)
    df = df[df["is_valid"].fillna(False)].copy()

    # 2. Drop rows with no lap time
    df = df.dropna(subset=["lap_time_s"])

    # 3. Absolute bounds filter
    df = df[(df["lap_time_s"] >= _MIN_LAP_S) & (df["lap_time_s"] <= _MAX_LAP_S)]

    # 4. Per-session outlier removal
    if "session_id" in df.columns:
        session_medians = df.groupby("session_id")["lap_time_s"].transform("median")
        session_stds = df.groupby("session_id")["lap_time_s"].transform("std").fillna(1.0)
        z_scores = (df["lap_time_s"] - session_medians).abs() / session_stds
        df = df[z_scores <= _OUTLIER_SD]
    else:
        median = df["lap_time_s"].median()
        std = df["lap_time_s"].std() or 1.0
        z_scores = (df["lap_time_s"] - median).abs() / std
        df = df[z_scores <= _OUTLIER_SD]

    # 5. Drop rows with unknown / missing tire compound
    df = df[df["tire_compound"].notna() & (df["tire_compound"] != "UNKNOWN")]

    n_after = len(df)
    log.info("data_cleaner: %d → %d rows (removed %d)", n_before, n_after, n_before - n_after)

    return df.reset_index(drop=True)
