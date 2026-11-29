"""Deterministic dataset ingestion for New York Airbnb 2024 Open Data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DEFAULT_DATASET_PATH = Path("~/Downloads/new-york-dataset.zip").expanduser()

REQUIRED_COLUMNS: frozenset[str] = frozenset(
    {
        "id",
        "name",
        "host_id",
        "host_name",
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
        "bedrooms",
        "beds",
        "baths",
    }
)


def load_raw_listings(source: Path | str = DEFAULT_DATASET_PATH) -> pd.DataFrame:
    """Load the raw New York Airbnb CSV/ZIP dataset and validate required columns.

    Args:
        source: Path to the raw CSV or compressed ZIP dataset.

    Returns:
        Raw pandas DataFrame containing the loaded listings.

    Raises:
        FileNotFoundError: If the dataset file does not exist.
        ValueError: If any required column is missing from the dataset.
    """
    path = Path(source).expanduser()
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at {path}")

    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    return df
