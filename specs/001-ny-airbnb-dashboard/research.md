# Research & Architectural Decisions: New York Airbnb 2024 Dashboard

**Feature**: `001-ny-airbnb-dashboard`  
**Date**: 2026-11-29  
**Related Spec**: [spec.md](./spec.md)

---

## 1. Static Dash Compilation for GitHub Pages

- **Decision**: Build a pure Python Dash application (`dash >= 2.18.0`) whose interactive cross-filtering runs via `dash.clientside_callback` JavaScript over a pre-processed, columnar JSON dataset (`assets/data/listings.json`), exported to a static `dist/` directory by a Python build script (`src/new_york_airbnb/build_static.py`) for GitHub Pages.
- **Rationale**:
  - GitHub Pages only serves static HTML, CSS, and JavaScript.
  - Running full Python in WebAssembly (Pyodide/PyScript) incurs a 4–8 second cold-start penalty and >20 MB payload.
  - By generating the initial Dash HTML, layout JSON (`_dash-layout`), dependency graph (`_dash-dependencies`), component suite JS bundles, and CSS via Flask's `test_client()` at build time—and embedding a lightweight `fetch()` interceptor in `index.html` for `/_dash-layout` and `/_dash-dependencies`—`dash-renderer` boots natively as a zero-backend static web application with <100ms filter latency.
- **Alternatives Considered**:
  - *Dash + Pyodide (WASM)*: Rejected due to cold-start latency and large WASM bundle size.
  - *Separate React/D3 rewrite*: Rejected because it violates the user requirement to use Plotly Dash.

## 2. Geospatial Rendering & Performance (20,758 Points)

- **Decision**: Use Plotly `go.Scattermap` (`scatter_map` with `open-street-map` tiles, zero API token required) with `cluster=dict(enabled=True)` and client-side spatial filtering.
- **Rationale**:
  - Rendering 20,758 individual DOM/WebGL markers simultaneously degrades frame rates on lower-end laptops.
  - Plotly's built-in MapLibre `cluster` mode aggregates dense clusters at city-wide zoom levels and expands into individual color-encoded pins (using Viridis/Cividis perceptual price scales) as the user zooms into neighborhoods.
  - `open-street-map` tiles require zero API keys, eliminating secret exposure on public GitHub Pages.
- **Alternatives Considered**:
  - *Mapbox GL JS custom style*: Requires exposing a Mapbox public token and billing account setup.
  - *CartoDB Positron*: Clean, but user explicitly selected OpenStreetMap Standard (`open-street-map`) during clarification.

## 3. Data Cleaning, Outlier Policy & Statistical Rigor

- **Decision**:
  - Drop invalid records where `price <= 0` or coordinates fall outside NYC bounding box (`lat` in `[40.48, 40.92]`, `lon` in `[-74.28, -73.68]`).
  - Parse `rating` safely (coercing non-numeric strings such as `"No rating"` / `"New"` to `NaN` while preserving an `"unrated"` boolean flag).
  - Precompute global robust statistics (Median, Q1, Q3, P95, P99 = `$999`) and Local Law 18 segmentation (`minimum_nights >= 30` vs `< 30`).
  - Default visual axes to `price <= $999` (P99) with a UI toggle (`"Incluir extremos > $999"`) and a linear/logarithmic scale switch.
- **Rationale**:
  - In the 2024 dataset (`n = 20,758`), `price` exhibits severe positive skew (Median `$125`, Mean `$187.78`, Std `$1,022.80`, P99 `$999`). Without P99 default capping and log-scale support, linear histograms and boxplots compress 99% of listings into an unreadable sliver.
- **Alternatives Considered**:
  - *Hard truncation at $999*: Rejected because hiding the top 1% permanently violates data integrity.

## 4. Edward Tufte Graphical Excellence Implementation

- **Decision**: Enforce strict Tufte styling across all four statistical figures:
  1. **Price Distribution (KDE + Minimalist Boxplot)**: No background fill (`plot_bgcolor="rgba(0,0,0,0)"`), no vertical gridlines, subtle horizontal tick marks, direct text annotations for Median (`$125`), Q1 (`$80`), and Q3 (`$199`).
  2. **Borough Comparison (Ordered Cleveland Dot Plot)**: 5 boroughs ordered by median price with horizontal IQR range lines—replacing cluttered grouped bar charts.
  3. **Local Law 18 Discontinuity (Minimum Nights Histogram)**: Bar chart starting strictly at baseline zero, with a vertical reference line and direct annotation at `30 noites (Lei Local 18)`.
  4. **Price vs. Review Velocity (2D Density / Hexbin)**: Perceptually uniform `Cividis` / `Viridis` colormap; zero rainbow palettes.
- **Rationale**: Tufte principles carry 40% of the project evaluation weight. High data-to-ink ratio, zero-baseline integrity, and direct labeling eliminate chartjunk and maximize analytical clarity.

## 5. Figma-First System Design & Airbnb Visual Tokens

- **Decision**: Create the Figma project first via the Figma MCP server (`figma`) with 4 frames:
  1. `01 - Design Tokens` (Colors: `#FF385C` Rausch Coral, `#222222` Charcoal, `#717171` Hof, `#F7F7F7` Fog, `#FFFFFF` Pure White; Typography: Inter / system sans-serif scale; Elevation shadows & 12px/16px radii).
  2. `02 - Desktop Dual-Pane Overview` (Sticky top filter bar, left scrollable KPI + listing cards, right sticky OpenStreetMap canvas).
  3. `03 - Desktop Tufte Statistical Insights` (2×2 grid of Tufte charts + Portuguese narrative insight cards).
  4. `04 - Mobile Responsive Layout` (Stacked filter drawer, toggleable List/Map view).
- **Rationale**: Aligns implementation CSS (`src/new_york_airbnb/assets/airbnb_theme.css`) directly with Figma design tokens.
