"""Unit tests verifying Edward Tufte graphical integrity across all 6 charts."""

from __future__ import annotations

import pandas as pd

from new_york_airbnb.components.tufte_charts import (
    build_availability_bimodal_figure,
    build_borough_dotplot_figure,
    build_ll18_regime_share_figure,
    build_price_distribution_figure,
    build_room_type_by_borough_figure,
    build_top_neighbourhoods_figure,
)


def _sample_clean_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5, 6],
            "neighbourhood_group": [
                "Manhattan",
                "Manhattan",
                "Brooklyn",
                "Queens",
                "Bronx",
                "Staten Island",
            ],
            "neighbourhood": [
                "SoHo",
                "Midtown",
                "Williamsburg",
                "Astoria",
                "Concourse",
                "St. George",
            ],
            "room_type": [
                "Entire home/apt",
                "Private room",
                "Entire home/apt",
                "Private room",
                "Private room",
                "Entire home/apt",
            ],
            "price": [250.0, 1200.0, 140.0, 95.0, 80.0, 110.0],
            "minimum_nights": [30, 30, 5, 30, 2, 30],
            "availability_365": [300, 120, 45, 210, 15, 180],
        }
    )


def test_price_distribution_tufte_integrity() -> None:
    """Price distribution must have transparent background and zero-baseline histogram."""
    df = _sample_clean_df()
    fig = build_price_distribution_figure(df, include_outliers=False, log_scale=False)
    assert fig.layout.paper_bgcolor == "rgba(0,0,0,0)"
    assert fig.layout.plot_bgcolor == "rgba(0,0,0,0)"
    assert fig.layout.yaxis2.rangemode == "tozero"
    assert max(fig.data[1].x) <= 999.0


def test_borough_dotplot_and_dumbbell_zero_baseline() -> None:
    """Borough Cleveland dot plot and Room Type dumbbell must preserve zero baseline."""
    df = _sample_clean_df()
    fig_b = build_borough_dotplot_figure(df)
    assert fig_b.layout.xaxis.rangemode == "tozero"
    assert fig_b.layout.xaxis.showgrid is False

    fig_r = build_room_type_by_borough_figure(df)
    assert fig_r.layout.xaxis.rangemode == "tozero"
    assert fig_r.layout.showlegend is True


def test_ll18_share_and_availability_zero_baseline() -> None:
    """LL18 stacked bars and availability boxplot must preserve zero baseline."""
    df = _sample_clean_df()
    fig_ll18 = build_ll18_regime_share_figure(df)
    assert fig_ll18.layout.barmode == "stack"
    assert fig_ll18.layout.xaxis.rangemode == "tozero"

    fig_av = build_availability_bimodal_figure(df)
    assert fig_av.layout.xaxis.rangemode == "tozero"


def test_top_neighbourhoods_lollipop_uses_cividis() -> None:
    """Top neighborhoods lollipop must use Cividis colorscale and zero baseline."""
    df = _sample_clean_df()
    fig = build_top_neighbourhoods_figure(df, top_n=6)
    assert fig.layout.xaxis.rangemode == "tozero"
    colorscale_colors = [c[1].lower() for c in fig.data[-1].marker.colorscale]
    assert len(colorscale_colors) > 2
    assert "#00224e" in colorscale_colors or "#00204c" in colorscale_colors
