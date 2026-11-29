"""Main responsive dual-pane Dash layout adhering to Airbnb & Tufte design tokens."""

from __future__ import annotations

import pandas as pd
from dash import dcc, html

from new_york_airbnb.components.kpi_strip import build_kpi_strip
from new_york_airbnb.components.map_view import build_map_component
from new_york_airbnb.components.narrative_panel import build_narrative_panel
from new_york_airbnb.components.navbar import build_navbar
from new_york_airbnb.components.tufte_charts import (
    build_availability_bimodal_figure,
    build_borough_dotplot_figure,
    build_ll18_regime_share_figure,
    build_price_distribution_figure,
    build_room_type_by_borough_figure,
    build_top_neighbourhoods_figure,
)
from new_york_airbnb.data.statistics import GlobalSummary


def build_app_layout(df: pd.DataFrame, summary: GlobalSummary) -> html.Div:
    """Construct the streamlined analytical dual-pane Dash application layout."""
    return html.Div(
        children=[
            build_navbar(),
            html.Main(
                className="ny-dual-pane",
                children=[
                    html.Section(
                        className="ny-left-pane",
                        children=[
                            build_kpi_strip(
                                total_records=summary.total_records,
                                median_price=summary.median_price,
                                pct_long_term=summary.pct_long_term,
                                avg_rating=summary.avg_rating,
                            ),
                            build_narrative_panel(summary),
                            html.Div(
                                className="ny-tufte-grid",
                                children=[
                                    html.Div(
                                        className="ny-chart-card",
                                        children=[
                                            dcc.Graph(
                                                id="chart-price-dist",
                                                figure=build_price_distribution_figure(df),
                                                config={"displaylogo": False},
                                            )
                                        ],
                                    ),
                                    html.Div(
                                        className="ny-chart-card",
                                        children=[
                                            dcc.Graph(
                                                id="chart-borough-iqr",
                                                figure=build_borough_dotplot_figure(df),
                                                config={"displaylogo": False},
                                            )
                                        ],
                                    ),
                                    html.Div(
                                        className="ny-chart-card",
                                        children=[
                                            dcc.Graph(
                                                id="chart-room-borough",
                                                figure=build_room_type_by_borough_figure(df),
                                                config={"displaylogo": False},
                                            )
                                        ],
                                    ),
                                    html.Div(
                                        className="ny-chart-card",
                                        children=[
                                            dcc.Graph(
                                                id="chart-ll18-share",
                                                figure=build_ll18_regime_share_figure(df),
                                                config={"displaylogo": False},
                                            )
                                        ],
                                    ),
                                    html.Div(
                                        className="ny-chart-card",
                                        children=[
                                            dcc.Graph(
                                                id="chart-availability",
                                                figure=build_availability_bimodal_figure(df),
                                                config={"displaylogo": False},
                                            )
                                        ],
                                    ),
                                    html.Div(
                                        className="ny-chart-card",
                                        children=[
                                            dcc.Graph(
                                                id="chart-top-hoods",
                                                figure=build_top_neighbourhoods_figure(df),
                                                config={"displaylogo": False},
                                            )
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                    html.Section(
                        className="ny-right-pane",
                        children=[build_map_component(df)],
                    ),
                ],
            ),
        ]
    )
