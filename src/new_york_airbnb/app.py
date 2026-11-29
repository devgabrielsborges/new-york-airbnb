"""Main Plotly Dash application factory and local development entrypoint."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from dash import Dash

from new_york_airbnb.callbacks.cross_filters import register_callbacks
from new_york_airbnb.data.cleaner import clean_listings
from new_york_airbnb.data.exporter import DEFAULT_EXPORT_PATH, export_columnar_json
from new_york_airbnb.data.loader import DEFAULT_DATASET_PATH, load_raw_listings
from new_york_airbnb.data.statistics import compute_global_summary
from new_york_airbnb.layout.app_layout import build_app_layout


def _load_clean_dataframe(dataset_path: Path | str) -> pd.DataFrame:
    """Load cleaned DataFrame from raw source or fallback to exported listings.json."""
    source = Path(dataset_path).expanduser()
    if source.exists():
        if not DEFAULT_EXPORT_PATH.exists():
            export_columnar_json(source=source, destination=DEFAULT_EXPORT_PATH)
        return clean_listings(load_raw_listings(source))

    if DEFAULT_EXPORT_PATH.exists():
        payload = json.loads(DEFAULT_EXPORT_PATH.read_text(encoding="utf-8"))
        return pd.DataFrame(payload["columns"])

    raise FileNotFoundError(
        f"Neither raw dataset ({source}) nor exported JSON ({DEFAULT_EXPORT_PATH}) found."
    )


def create_app(dataset_path: Path | str = DEFAULT_DATASET_PATH) -> Dash:
    """Create and configure the New York Airbnb 2024 Dash application."""
    clean_df = _load_clean_dataframe(dataset_path)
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
