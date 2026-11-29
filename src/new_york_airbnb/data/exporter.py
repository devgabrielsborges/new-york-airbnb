"""Columnar JSON exporter conforming to dashboard_data_contract.json."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from new_york_airbnb.data.cleaner import clean_listings
from new_york_airbnb.data.loader import DEFAULT_DATASET_PATH, load_raw_listings
from new_york_airbnb.data.statistics import compute_global_summary

DEFAULT_EXPORT_PATH = Path(__file__).resolve().parent.parent / "assets" / "data" / "listings.json"


def build_columnar_payload(df: pd.DataFrame) -> dict[str, Any]:
    """Build compact columnar JSON dictionary for client-side Dash filtering.

    Args:
        df: Cleaned listings DataFrame.

    Returns:
        Dictionary matching ``contracts/dashboard_data_contract.json``.
    """
    summary = compute_global_summary(df)
    ratings_list = [None if pd.isna(v) else round(float(v), 2) for v in df["rating"]]

    return {
        "metadata": {
            "total_records": summary.total_records,
            "p99_price": summary.p99_price,
            "global_median_price": summary.median_price,
            "pct_long_term_global": summary.pct_long_term,
            "generated_at": datetime.now(tz=UTC).isoformat(),
        },
        "columns": {
            "id": df["id"].astype(int).tolist(),
            "name": df["name"].astype(str).tolist(),
            "neighbourhood_group": df["neighbourhood_group"].astype(str).tolist(),
            "neighbourhood": df["neighbourhood"].astype(str).tolist(),
            "latitude": df["latitude"].round(5).tolist(),
            "longitude": df["longitude"].round(5).tolist(),
            "room_type": df["room_type"].astype(str).tolist(),
            "price": df["price"].round(2).tolist(),
            "minimum_nights": df["minimum_nights"].astype(int).tolist(),
            "number_of_reviews": df["number_of_reviews"].astype(int).tolist(),
            "reviews_per_month": df["reviews_per_month"].round(2).tolist(),
            "availability_365": df["availability_365"].astype(int).tolist(),
            "rating": ratings_list,
        },
    }


def export_columnar_json(
    source: Path | str = DEFAULT_DATASET_PATH,
    destination: Path | str = DEFAULT_EXPORT_PATH,
) -> Path:
    """Load, clean, and export columnar JSON for client-side dashboard consumption.

    Args:
        source: Raw dataset path.
        destination: Output JSON path.

    Returns:
        Resolved output ``Path``.
    """
    raw_df = load_raw_listings(source)
    clean_df = clean_listings(raw_df)
    payload = build_columnar_payload(clean_df)

    out_path = Path(destination)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return out_path


if __name__ == "__main__":
    output = export_columnar_json()
    print(f"Exported columnar dataset to {output}")
