"""Minimalist KPI strip component displaying filtered summary metrics."""

from __future__ import annotations

from dash import html


def build_kpi_strip(
    total_records: int,
    median_price: float,
    pct_long_term: float,
    avg_rating: float,
) -> html.Div:
    """Build the 4-column KPI strip initialized with global baseline values."""
    return html.Div(
        className="ny-kpi-strip",
        children=[
            html.Div(
                className="ny-kpi-card",
                children=[
                    html.Div("Imóveis listados", className="ny-kpi-label"),
                    html.Div(
                        f"{total_records:,}".replace(",", "."),
                        id="kpi-count",
                        className="ny-kpi-value",
                    ),
                ],
            ),
            html.Div(
                className="ny-kpi-card",
                children=[
                    html.Div("Preço mediano", className="ny-kpi-label"),
                    html.Div(f"${median_price:,.0f}", id="kpi-median", className="ny-kpi-value"),
                ],
            ),
            html.Div(
                className="ny-kpi-card",
                children=[
                    html.Div("Estadia longa (30+d)", className="ny-kpi-label"),
                    html.Div(
                        f"{pct_long_term:.1f}%".replace(".", ","),
                        id="kpi-ll18",
                        className="ny-kpi-value",
                    ),
                ],
            ),
            html.Div(
                className="ny-kpi-card",
                children=[
                    html.Div("Nota média", className="ny-kpi-label"),
                    html.Div(
                        f"★ {avg_rating:.2f}".replace(".", ","),
                        id="kpi-rating",
                        className="ny-kpi-value",
                    ),
                ],
            ),
        ],
    )
