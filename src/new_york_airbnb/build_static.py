"""Static site exporter compiling the Dash app into dist/ for GitHub Pages."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

from new_york_airbnb.app import create_app
from new_york_airbnb.data.loader import DEFAULT_DATASET_PATH

DEFAULT_DIST_DIR = Path("dist")


def _rewrite_absolute_paths(html: str) -> str:
    """Convert root-relative Dash URLs into subpath-safe relative URLs for GitHub Pages."""
    html = html.replace('src="/_dash-', 'src="_dash-')
    html = html.replace('href="/_dash-', 'href="_dash-')
    html = html.replace('href="/_favicon.ico', 'href="_favicon.ico')
    html = html.replace('src="/assets/', 'src="assets/')
    html = html.replace('href="/assets/', 'href="assets/')
    return html


def build_static_site(
    output_dir: Path | str = DEFAULT_DIST_DIR,
    dataset_path: Path | str = DEFAULT_DATASET_PATH,
) -> Path:
    """Export the Dash application into a zero-backend static bundle.

    Args:
        output_dir: Destination directory (default: ``dist``).
        dataset_path: Raw dataset path used to initialize layout and JSON payload.

    Returns:
        Resolved output directory ``Path``.
    """
    out_path = Path(output_dir)
    if out_path.exists():
        shutil.rmtree(out_path)
    out_path.mkdir(parents=True, exist_ok=True)

    app = create_app(dataset_path=dataset_path)
    client = app.server.test_client()

    index_resp = client.get("/")
    if index_resp.status_code != 200:
        raise RuntimeError(f"Failed to render Dash root: {index_resp.status_code}")
    html = index_resp.get_data(as_text=True)

    layout_json = client.get("/_dash-layout").get_data(as_text=True)
    deps_json = client.get("/_dash-dependencies").get_data(as_text=True)

    (out_path / "_dash-layout").write_text(layout_json, encoding="utf-8")
    (out_path / "_dash-dependencies").write_text(deps_json, encoding="utf-8")

    # Fetch all component-suite JS/CSS assets referenced in HTML + async lazy chunks
    suite_urls = set(re.findall(r'(/_dash-component-suites/[^"\']+)', html))
    extra_async_urls = {
        "/_dash-component-suites/dash/dcc/async-datepicker.js",
        "/_dash-component-suites/dash/dcc/async-dropdown.js",
        "/_dash-component-suites/dash/dcc/async-slider.js",
        "/_dash-component-suites/dash/dcc/async-graph.js",
        "/_dash-component-suites/dash/dcc/async-markdown.js",
        "/_dash-component-suites/plotly/package_data/plotly.min.js",
    }
    for url in suite_urls | extra_async_urls:
        clean_url = url.split("?")[0]
        resp = client.get(url)
        if resp.status_code == 200:
            target = out_path / clean_url.lstrip("/")
            target.parent.mkdir(parents=True, exist_ok=True)
            raw_bytes = resp.get_data()
            if clean_url.endswith(".js"):
                text = raw_bytes.decode("utf-8", errors="ignore")
                text = text.replace('"/_dash-component-suites/', '"_dash-component-suites/')
                text = text.replace("'/_dash-component-suites/", "'_dash-component-suites/")
                target.write_text(text, encoding="utf-8")
            else:
                target.write_bytes(raw_bytes)

    favicon_resp = client.get("/_favicon.ico")
    if favicon_resp.status_code == 200:
        (out_path / "_favicon.ico").write_bytes(favicon_resp.get_data())

    # Copy custom assets (CSS, JS, data/listings.json)
    assets_src = Path(__file__).resolve().parent / "assets"
    shutil.copytree(assets_src, out_path / "assets", dirs_exist_ok=True)

    # Inject inline static fetch/XHR bootstrap so Dash boots cleanly without Flask
    bootstrap_script = (
        "<script>"
        "window.__DASH_STATIC_LAYOUT__=" + json.dumps(json.loads(layout_json)) + ";"
        "window.__DASH_STATIC_DEPS__=" + json.dumps(json.loads(deps_json)) + ";"
        "(function(){"
        "const origFetch=window.fetch;"
        "const jsonHdr={'Content-Type':'application/json'};"
        "window.fetch=function(input,init){"
        "const u=typeof input==='string'?input:(input&&input.url)||'';"
        "if(u.includes('_dash-layout')){"
        "const b=JSON.stringify(window.__DASH_STATIC_LAYOUT__);"
        "return Promise.resolve(new Response(b,{status:200,headers:jsonHdr}));"
        "}"
        "if(u.includes('_dash-dependencies')){"
        "const b=JSON.stringify(window.__DASH_STATIC_DEPS__);"
        "return Promise.resolve(new Response(b,{status:200,headers:jsonHdr}));"
        "}"
        "return origFetch.apply(this,arguments);"
        "};"
        "})();"
        "</script>"
    )

    html = _rewrite_absolute_paths(html)
    plotly_preload = (
        '<script src="_dash-component-suites/plotly/package_data/plotly.min.js"></script>'
    )
    html = html.replace("<head>", f"<head>\n{bootstrap_script}\n{plotly_preload}", 1)
    (out_path / "index.html").write_text(html, encoding="utf-8")
    (out_path / ".nojekyll").write_text("", encoding="utf-8")
    return out_path


if __name__ == "__main__":
    dest = build_static_site()
    print(f"Static bundle exported to {dest.resolve()}")
