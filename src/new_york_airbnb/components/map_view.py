"""Clustered Carto Positron geospatial view using Plotly go.Scattermap."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import dcc


def _compute_marker_sizes(reviews: pd.Series) -> list[float]:
    """Scale marker diameters proportionally to sqrt(number_of_reviews) within [6, 20] px."""
    scaled = 6.0 + np.minimum(np.sqrt(reviews.clip(lower=0).to_numpy(dtype=float)), 14.0)
    return [round(float(s), 1) for s in scaled]


def build_map_figure(df: pd.DataFrame) -> go.Figure:
    """Create a minimalist Carto Positron map with size-encoded, clustered markers.

    Args:
        df: Cleaned listings DataFrame (or initial subset).

    Returns:
        Configured ``plotly.graph_objects.Figure`` using ``carto-positron`` tiles.
    """
    display_df = df if len(df) <= 5000 else df.sample(n=5000, random_state=42)
    capped_price = display_df["price"].clip(upper=999.0)
    marker_sizes = _compute_marker_sizes(display_df["number_of_reviews"])
    rating_labels = [f"★ {r:.2f}" if pd.notna(r) else "Sem avaliação" for r in display_df["rating"]]

    fig = go.Figure(
        go.Scattermap(
            lat=display_df["latitude"],
            lon=display_df["longitude"],
            mode="markers",
            cluster=dict(
                enabled=True,
                maxzoom=13,
                step=28,
                color="#222222",
                opacity=0.85,
            ),
            marker=dict(
                size=marker_sizes,
                sizemode="diameter",
                color=capped_price,
                colorscale="Cividis",
                cmin=0,
                cmax=500,
                opacity=0.82,
                showscale=True,
                colorbar=dict(
                    title=dict(text="USD/noite", font=dict(size=11)),
                    thickness=12,
                    len=0.45,
                    x=0.98,
                    xanchor="right",
                    y=0.5,
                    bgcolor="rgba(255,255,255,0.85)",
                ),
            ),
            text=display_df["name"],
            customdata=list(
                zip(
                    display_df["neighbourhood_group"],
                    display_df["neighbourhood"],
                    display_df["room_type"],
                    display_df["price"],
                    display_df["minimum_nights"],
                    display_df["number_of_reviews"],
                    display_df["availability_365"],
                    rating_labels,
                    strict=True,
                )
            ),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "%{customdata[0]} · %{customdata[1]}<br>"
                "Tipo: %{customdata[2]} · %{customdata[7]}<br>"
                "Diária: <b>$%{customdata[3]:.0f}</b> · Mín: %{customdata[4]} noites<br>"
                "Avaliações: %{customdata[5]} · Disponível: %{customdata[6]} dias/ano"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        map=dict(
            style="carto-positron",
            center=dict(lat=40.7306, lon=-73.9352),
            zoom=10.3,
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        uirevision="nyc-map-view",
    )
    return fig


def build_map_component(df: pd.DataFrame) -> dcc.Graph:
    """Wrap the Plotly map figure into a responsive Dash Graph component."""
    return dcc.Graph(
        id="nyc-airbnb-map",
        figure=build_map_figure(df),
        style={"height": "100%", "width": "100%"},
        config={"displayModeBar": True, "scrollZoom": True, "displaylogo": False},
    )
