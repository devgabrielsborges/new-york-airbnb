"""Integration test verifying static bundle export for GitHub Pages."""

from __future__ import annotations

from pathlib import Path

import pytest

from new_york_airbnb.build_static import build_static_site
from new_york_airbnb.data.loader import DEFAULT_DATASET_PATH


@pytest.mark.skipif(not Path(DEFAULT_DATASET_PATH).exists(), reason="Local zip dataset not present")
def test_static_build_creates_valid_bundle(tmp_path: Path) -> None:
    """Static build must produce index.html, relative assets, and listings.json."""
    dist_dir = tmp_path / "dist"
    out = build_static_site(output_dir=dist_dir, dataset_path=DEFAULT_DATASET_PATH)

    index_file = out / "index.html"
    assert index_file.exists()
    html = index_file.read_text(encoding="utf-8")
    assert "__DASH_STATIC_LAYOUT__" in html
    assert "__DASH_STATIC_DEPS__" in html
    assert 'src="/_dash-' not in html
    assert (out / ".nojekyll").exists()
    assert (out / "assets" / "airbnb_theme.css").exists()
    assert (out / "assets" / "clientside_engine.js").exists()
    assert (out / "assets" / "data" / "listings.json").exists()
