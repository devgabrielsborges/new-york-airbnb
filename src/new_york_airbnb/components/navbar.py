"""Top Airbnb-inspired navbar and multi-dimensional filter bar in PT-BR."""

from __future__ import annotations

from dash import dcc, html

BOROUGH_OPTIONS = [
    {"label": "Manhattan", "value": "Manhattan"},
    {"label": "Brooklyn", "value": "Brooklyn"},
    {"label": "Queens", "value": "Queens"},
    {"label": "Bronx", "value": "Bronx"},
    {"label": "Staten Island", "value": "Staten Island"},
]

ROOM_TYPE_OPTIONS = [
    {"label": "Imóvel inteiro", "value": "Entire home/apt"},
    {"label": "Quarto privativo", "value": "Private room"},
    {"label": "Quarto compartilhado", "value": "Shared room"},
    {"label": "Quarto de hotel", "value": "Hotel room"},
]


def build_navbar() -> html.Header:
    """Build the sticky top navigation bar and cross-filter controls."""
    return html.Header(
        className="ny-navbar",
        children=[
            html.Div(
                className="ny-navbar-top",
                children=[
                    html.Div(
                        className="ny-brand",
                        children=[
                            html.Span("ny airbnb · 2024"),
                            html.Span("Dados abertos · 20.758 imóveis", className="ny-brand-sub"),
                        ],
                    ),
                    html.Div(
                        style={"display": "flex", "gap": "16px", "alignItems": "center"},
                        children=[
                            dcc.Checklist(
                                id="toggle-outliers",
                                options=[{"label": " Mostrar acima de $999", "value": "include"}],
                                value=[],
                                style={"fontSize": "12px", "fontWeight": "600"},
                            ),
                            dcc.RadioItems(
                                id="toggle-scale",
                                options=[
                                    {"label": " Linear", "value": "linear"},
                                    {"label": " Log", "value": "log"},
                                ],
                                value="linear",
                                inline=True,
                                style={"fontSize": "12px", "display": "flex", "gap": "10px"},
                            ),
                        ],
                    ),
                ],
            ),
            html.Div(
                className="ny-filter-bar",
                children=[
                    html.Div(
                        className="ny-filter-group",
                        children=[
                            html.Label("Distrito", className="ny-filter-label"),
                            dcc.Dropdown(
                                id="filter-borough",
                                options=BOROUGH_OPTIONS,
                                value=[],
                                multi=True,
                                placeholder="Todos os distritos",
                            ),
                        ],
                    ),
                    html.Div(
                        className="ny-filter-group",
                        children=[
                            html.Label("Tipo de imóvel", className="ny-filter-label"),
                            dcc.Dropdown(
                                id="filter-room-type",
                                options=ROOM_TYPE_OPTIONS,
                                value=[],
                                multi=True,
                                placeholder="Todos os tipos",
                            ),
                        ],
                    ),
                    html.Div(
                        className="ny-filter-group",
                        children=[
                            html.Label("Preço por noite (USD)", className="ny-filter-label"),
                            dcc.RangeSlider(
                                id="filter-price-range",
                                min=0,
                                max=999,
                                step=10,
                                value=[0, 999],
                                marks={0: "$0", 250: "$250", 500: "$500", 999: "$999+"},
                                tooltip={"placement": "bottom", "always_visible": False},
                            ),
                        ],
                    ),
                    html.Div(
                        className="ny-filter-group",
                        children=[
                            html.Label("Estadia mínima", className="ny-filter-label"),
                            dcc.RadioItems(
                                id="filter-stay-regime",
                                options=[
                                    {"label": " Todas", "value": "all"},
                                    {"label": " Curta (<30d)", "value": "short"},
                                    {"label": " Longa (30+d)", "value": "long"},
                                ],
                                value="all",
                                inline=True,
                                style={"fontSize": "12px", "display": "flex", "gap": "8px"},
                            ),
                        ],
                    ),
                    html.Div(
                        className="ny-filter-group",
                        children=[
                            html.Label("Nota mínima (★)", className="ny-filter-label"),
                            dcc.Slider(
                                id="filter-min-rating",
                                min=0.0,
                                max=5.0,
                                step=0.5,
                                value=0.0,
                                marks={0: "Todas", 3: "3.0", 4: "4.0", 5: "5.0"},
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )
