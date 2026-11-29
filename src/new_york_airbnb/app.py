"""Main Plotly Dash application factory and local development entrypoint."""

from __future__ import annotations

from pathlib import Path

from dash import Dash

from new_york_airbnb.callbacks.cross_filters import register_callbacks
from new_york_airbnb.data.cleaner import clean_listings
from new_york_airbnb.data.exporter import DEFAULT_EXPORT_PATH, export_columnar_json
from new_york_airbnb.data.loader import DEFAULT_DATASET_PATH, load_raw_listings
from new_york_airbnb.data.statistics import compute_global_summary
from new_york_airbnb.layout.app_layout import build_app_layout


def create_app(dataset_path: Path | str = DEFAULT_DATASET_PATH) -> Dash:
    """Create and configure the New York Airbnb 2024 Dash application."""
    if not DEFAULT_EXPORT_PATH.exists():
        export_columnar_json(source=dataset_path, destination=DEFAULT_EXPORT_PATH)

    raw_df = load_raw_listings(dataset_path)
    clean_df = clean_listings(raw_df)
    summary = compute_global_summary(clean_df)

    assets_dir = Path(__file__).resolve().parent / "assets"
    app = Dash(
        __name__,
        title="NY Airbnb 2024 · Dashboard Interativo",
        assets_folder=str(assets_dir),
        update_title=None,
    )
    app.layout = build_app_layout(clean_df, summary)
    register_callbacks(app)
    return app


def main() -> None:
    """Run local Dash development server."""
    app = create_app()
    app.run(debug=True, host="127.0.0.1", port=8050)


if __name__ == "__main__":
    main()
