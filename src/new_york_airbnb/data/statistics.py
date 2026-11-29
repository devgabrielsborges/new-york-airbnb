"""Statistical summaries and distributional metrics for New York Airbnb 2024."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class GlobalSummary:
    """Immutable container for global dataset summary statistics."""

    total_records: int
    median_price: float
    q1_price: float
    q3_price: float
    p99_price: float
    pct_long_term: float
    avg_rating: float


@dataclass(frozen=True)
class BoroughSummary:
    """Price distribution summary for a single NYC borough."""

    neighbourhood_group: str
    count: int
    median_price: float
    q1_price: float
    q3_price: float


def compute_global_summary(df: pd.DataFrame) -> GlobalSummary:
    """Compute global robust statistics (median, IQR, P99, LL18 share, mean rating).

    Args:
        df: Cleaned listings DataFrame.

    Returns:
        Populated ``GlobalSummary`` dataclass.
    """
    if df.empty:
        raise ValueError("Cannot compute summary on an empty DataFrame")

    prices = df["price"].to_numpy(dtype=float)
    q1, med, q3, p99 = np.percentile(prices, [25.0, 50.0, 75.0, 99.0])
    pct_long_term = float((df["minimum_nights"] >= 30).mean() * 100.0)
    rated = df["rating"].dropna()
    avg_rating = float(rated.mean()) if not rated.empty else 0.0

    return GlobalSummary(
        total_records=int(len(df)),
        median_price=round(float(med), 2),
        q1_price=round(float(q1), 2),
        q3_price=round(float(q3), 2),
        p99_price=round(float(p99), 2),
        pct_long_term=round(pct_long_term, 2),
        avg_rating=round(avg_rating, 2),
    )


def compute_borough_summaries(df: pd.DataFrame) -> list[BoroughSummary]:
    """Compute ordered price median and IQR per NYC borough.

    Args:
        df: Cleaned listings DataFrame.

    Returns:
        List of ``BoroughSummary`` ordered descending by ``median_price``.
    """
    summaries: list[BoroughSummary] = []
    for borough, grp in df.groupby("neighbourhood_group", sort=False):
        prices = grp["price"].to_numpy(dtype=float)
        q1, med, q3 = np.percentile(prices, [25.0, 50.0, 75.0])
        summaries.append(
            BoroughSummary(
                neighbourhood_group=str(borough),
                count=int(len(grp)),
                median_price=round(float(med), 2),
                q1_price=round(float(q1), 2),
                q3_price=round(float(q3), 2),
            )
        )

    summaries.sort(key=lambda item: item.median_price, reverse=True)
    return summaries
