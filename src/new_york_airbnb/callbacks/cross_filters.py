"""Dash clientside_callback registrations for zero-backend cross-filtering."""

from __future__ import annotations

from dash import ClientsideFunction, Dash, Input, Output, State


def register_callbacks(app: Dash) -> None:
    """Bind all interactive filter inputs to the JS clientside filtering engine."""
    app.clientside_callback(  # type: ignore[no-untyped-call]
        ClientsideFunction(namespace="nyAirbnb", function_name="updateDashboard"),
        Output("kpi-count", "children"),
        Output("kpi-median", "children"),
        Output("kpi-ll18", "children"),
        Output("kpi-rating", "children"),
        Output("nyc-airbnb-map", "figure"),
        Output("chart-price-dist", "figure"),
        Output("chart-borough-iqr", "figure"),
        Output("chart-room-borough", "figure"),
        Output("chart-ll18-share", "figure"),
        Output("chart-availability", "figure"),
        Output("chart-top-hoods", "figure"),
        Input("filter-borough", "value"),
        Input("filter-room-type", "value"),
        Input("filter-price-range", "value"),
        Input("filter-stay-regime", "value"),
        Input("filter-min-rating", "value"),
        Input("toggle-outliers", "value"),
        Input("toggle-scale", "value"),
        State("nyc-airbnb-map", "figure"),
        State("chart-price-dist", "figure"),
        State("chart-borough-iqr", "figure"),
        State("chart-room-borough", "figure"),
        State("chart-ll18-share", "figure"),
        State("chart-availability", "figure"),
        State("chart-top-hoods", "figure"),
    )
