"""Unit tests for data loading, cleaning, statistics, and JSON export contract."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from new_york_airbnb.data.cleaner import clean_listings
from new_york_airbnb.data.exporter import build_columnar_payload
from new_york_airbnb.data.loader import DEFAULT_DATASET_PATH, load_raw_listings
from new_york_airbnb.data.statistics import (
    compute_borough_summaries,
    compute_global_summary,
)


def _sample_raw_df() -> pd.DataFrame:
    """Create a deterministic synthetic raw DataFrame for isolated tests."""
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "name": ["Loft SoHo", "Invalid Zero", "Out of Bounds", "Queens Room", "Luxury PH"],
            "host_id": [10, 11, 12, 13, 14],
            "host_name": ["A", "B", "C", "D", "E"],
            "neighbourhood_group": [
                "Manhattan",
                "Brooklyn",
                "Manhattan",
                "Queens",
                "Manhattan",
            ],
            "neighbourhood": ["SoHo", "Williamsburg", "SoHo", "Astoria", "Tribeca"],
            "latitude": [40.72, 40.71, 35.0, 40.76, 40.71],
            "longitude": [-74.00, -73.95, -74.0, -73.92, -74.01],
            "room_type": [
                "Entire home/apt",
                "Private room",
                "Private room",
                "Private room",
                "Entire home/apt",
            ],
            "price": [200.0, 0.0, 150.0, 90.0, 1500.0],
            "minimum_nights": [30, 5, 10, 3, 35],
            "number_of_reviews": [12, 0, 1, 20, 4],
            "reviews_per_month": [1.2, None, 0.1, 2.0, 0.5],
            "availability_365": [180, 10, 50, 250, 90],
            "rating": ["4.9", "No rating", "4.5", "4.75", "New"],
            "bedrooms": ["Studio", "1", "2", "1", "3"],
            "beds": [1, 1, 2, 1, 3],
            "baths": ["1", "1", "1", "1", "2.5"],
        }
    )


def test_clean_listings_filters_invalid_price_and_coords() -> None:
    """Invalid prices (<=0) and out-of-bounds NYC coordinates must be dropped."""
    cleaned = clean_listings(_sample_raw_df())
    assert list(cleaned["id"]) == [1, 4, 5]
    assert cleaned["is_extreme_outlier"].tolist() == [False, False, True]
    assert cleaned["stay_regime"].tolist() == [
        "Longa (>=30 noites)",
        "Curta (<30 noites)",
        "Longa (>=30 noites)",
    ]
    assert cleaned.loc[cleaned["id"] == 1, "bedrooms"].iloc[0] == 0.0
    assert pd.isna(cleaned.loc[cleaned["id"] == 5, "rating"].iloc[0])


def test_statistics_and_borough_ordering() -> None:
    """Global summary and borough summaries must compute exact median/IQR ordering."""
    cleaned = clean_listings(_sample_raw_df())
    summary = compute_global_summary(cleaned)
    assert summary.total_records == 3
    assert summary.median_price == 200.0
    assert summary.pct_long_term == pytest.approx(66.67, abs=0.01)

    boroughs = compute_borough_summaries(cleaned)
    assert boroughs[0].neighbourhood_group == "Manhattan"
    assert boroughs[1].neighbourhood_group == "Queens"


def test_columnar_payload_contract() -> None:
    """Exported payload must satisfy dashboard_data_contract.json keys and lengths."""
    cleaned = clean_listings(_sample_raw_df())
    payload = build_columnar_payload(cleaned)
    assert set(payload.keys()) == {"metadata", "columns"}
    assert payload["metadata"]["total_records"] == 3
    expected_cols = {
        "id",
        "name",
        "neighbourhood_group",
        "neighbourhood",
        "latitude",
        "longitude",
        "room_type",
        "price",
        "minimum_nights",
        "number_of_reviews",
        "reviews_per_month",
        "availability_365",
        "rating",
    }
    assert set(payload["columns"].keys()) == expected_cols
    for col_values in payload["columns"].values():
        assert len(col_values) == 3


@pytest.mark.skipif(not Path(DEFAULT_DATASET_PATH).exists(), reason="Local zip dataset not present")
def test_real_dataset_global_metrics() -> None:
    """Verify real 2024 dataset statistics align with documented EDA baselines."""
    raw_df = load_raw_listings(DEFAULT_DATASET_PATH)
    cleaned = clean_listings(raw_df)
    summary = compute_global_summary(cleaned)
    assert summary.total_records > 20000
    assert summary.median_price == pytest.approx(125.0, abs=1.0)
    assert summary.pct_long_term > 50.0
