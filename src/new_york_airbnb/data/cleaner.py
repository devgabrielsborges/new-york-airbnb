"""Data sanitization and feature derivation for New York Airbnb 2024 listings."""

from __future__ import annotations

import numpy as np
import pandas as pd

NYC_LAT_MIN = 40.48
NYC_LAT_MAX = 40.92
NYC_LON_MIN = -74.28
NYC_LON_MAX = -73.68
P99_DEFAULT_THRESHOLD = 999.0


def _parse_numeric_or_zero_for_studio(series: pd.Series) -> pd.Series:
    """Convert string counts (including 'Studio' -> 0) to nullable float."""
    cleaned = series.astype(str).str.strip()
    cleaned = cleaned.replace({"Studio": "0", "studio": "0", "nan": np.nan, "": np.nan})
    return pd.to_numeric(cleaned, errors="coerce")


def clean_listings(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw listings, enforce NYC geographic bounds, and derive analytical flags.

    Args:
        raw_df: Raw DataFrame loaded by ``load_raw_listings``.

    Returns:
        Sanitized DataFrame with standardized types and derived columns:
        ``is_extreme_outlier`` and ``stay_regime``.
    """
    df = raw_df.copy()

    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df["minimum_nights"] = pd.to_numeric(df["minimum_nights"], errors="coerce")

    valid_mask = (
        df["price"].notna()
        & (df["price"] > 0.0)
        & df["latitude"].between(NYC_LAT_MIN, NYC_LAT_MAX)
        & df["longitude"].between(NYC_LON_MIN, NYC_LON_MAX)
        & df["minimum_nights"].notna()
        & (df["minimum_nights"] >= 1)
    )
    df = df.loc[valid_mask].copy()

    df["id"] = df["id"].astype("int64")
    df["name"] = df["name"].fillna("Sem título").astype(str).str.strip()
    df["neighbourhood_group"] = df["neighbourhood_group"].astype(str).str.strip()
    df["neighbourhood"] = df["neighbourhood"].astype(str).str.strip()
    df["room_type"] = df["room_type"].astype(str).str.strip()

    df["minimum_nights"] = df["minimum_nights"].astype("int64")
    df["number_of_reviews"] = (
        pd.to_numeric(df["number_of_reviews"], errors="coerce").fillna(0).astype("int64")
    )
    df["reviews_per_month"] = (
        pd.to_numeric(df["reviews_per_month"], errors="coerce").fillna(0.0).astype("float64")
    )
    df["availability_365"] = (
        pd.to_numeric(df["availability_365"], errors="coerce")
        .fillna(0)
        .clip(0, 365)
        .astype("int64")
    )

    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["bedrooms"] = _parse_numeric_or_zero_for_studio(df["bedrooms"])
    df["baths"] = pd.to_numeric(df["baths"], errors="coerce")
    df["beds"] = pd.to_numeric(df["beds"], errors="coerce").fillna(0).astype("int64")

    df["is_extreme_outlier"] = df["price"] > P99_DEFAULT_THRESHOLD
    df["stay_regime"] = np.where(
        df["minimum_nights"] >= 30,
        "Longa (>=30 noites)",
        "Curta (<30 noites)",
    )

    return df.reset_index(drop=True)
