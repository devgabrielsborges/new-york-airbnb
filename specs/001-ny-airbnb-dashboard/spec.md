# Feature Specification: Interactive New York Airbnb 2024 Open Data Dashboard

**Created**: 2026-11-29  
**Status**: Draft  
**Author**: devgabrielsborges  
**Spec ID**: NYABNB-001  

---

## 1. Problem Statement

New York City's accommodation market underwent a structural transformation in 2023–2024 following the strict enforcement of Local Law 18 (the Short-Term Rental Registration Law). While the New York Open Data 2024 dataset provides 20,758 listings across 22 attributes, exploratory analysis shows significant analytical hurdles:
- **Severe Distributional Skew**: The nightly price ranges from extreme low values to over $10,000, with a median of $125 and a mean of $187.78 (standard deviation $1,022.80). Standard linear visual representations obscure genuine market dynamics.
- **Regulatory Impact Obfuscation**: Over 50% of listings have shifted to a 30-night minimum stay (90th percentile = 30 nights) to bypass short-term registration mandates, a pattern invisible in unsegmented summaries.
- **Geographical Clustering**: Manhattan (38.7%) and Brooklyn (37.2%) comprise 76% of all inventory, whereas Staten Island accounts for only 1.4%, requiring multi-scale spatial exploration.
- **Lack of Integrated Exploratory Tools**: Existing tools are either static exploratory notebooks (such as `notebooks/1_eda.ipynb`) that lack end-user interactivity or fragmented dashboards that disregard graphical integrity and design standards.

**Objective**: Build a high-performance, interactive analytical dashboard using Plotly Dash and modular CSS, following an Airbnb-inspired system design, first prototyped in Figma, governed by Edward Tufte's principles of graphical excellence, and deployed statically to GitHub Pages.

## Clarifications

### Session 2026-11-29

- Q: How should the Plotly Dash application be compiled and executed on GitHub Pages given that GitHub Pages only serves static files? → A: Option B — Dash + Clientside JS Static Export (Python Dash/Plotly UI and initial chart generation, interactive cross-filtering via `clientside_callback` JS over pre-processed JSON, exported as static HTML/JS/CSS to GitHub Pages).
- Q: Which language should be used for the dashboard's UI labels, chart titles, and statistical explanations? → A: Option A — Portuguese (PT-BR) for all UI controls, Tufte chart titles, tooltips, and statistical explanations (keeping NYC proper nouns such as borough names recognizable).
- Q: Which map tile provider should the interactive map use for rendering New York City streets and neighborhoods? → A: Updated to `carto-positron` (CartoDB Positron minimalist light basemap, zero API token required) for maximum figure-ground contrast against data markers, removing the redundant listing cards tab to focus the left pane directly on KPIs, narrative insights, and Tufte statistical charts.
- Q: How should extreme price outliers (prices above the 99th percentile of $999/night) and zero-price listings be handled in default visualizations and statistical summaries? → A: Option A — Remove invalid `price <= 0` entries during cleaning; default chart ranges to P99 ($999) with an explicit UI toggle ("Incluir extremos > $999") while always reporting true global median/IQR.
- Q: What level of detail should the initial Figma design project include before starting the Dash implementation? → A: Option B — Core Design System + Key Screens (Design tokens for colors, typography, shadows, spacing; Desktop Dual-Pane Overview; Desktop Tufte Statistical Tab; and 1 Mobile responsive frame).

---

## 2. Research Context

The design and engineering of this dashboard are grounded in empirical visualization research, spatial data science, and urban regulatory literature:

| Source | Key Finding | Relevance to Solution |
|--------|-------------|-----------------------|
| **Tufte, E. R. (2001)**<br>*The Visual Display of Quantitative Information* | Data-to-ink ratio maximization; elimination of "chartjunk" (decorative fills, heavy gridlines); micro/macro multi-readings; graphic integrity. | Informs all chart designs: minimalist axes, sparklines, direct data annotations, zero-baseline integrity for magnitude comparisons, and elimination of non-data ink. |
| **Cleveland, W. S. & McGill, R. (1984)**<br>*Graphical Perception: Theory and Experimentation* | Position along a common scale is decoded with highest human accuracy, followed by length, angle, and area/color saturation. | Enforces dot plots, boxplots with IQR, and ordered bar charts over pie charts or radial diagrams. |
| **NYC Office of Special Enforcement (OSE) (2023–2024)**<br>*Local Law 18 Regulatory Reporting* | Mandatory host registration for stays <30 consecutive days with prohibition on unhosted rentals. | Dictates core analytical storytelling: partitioning listings by `minimum_nights < 30` vs `minimum_nights >= 30` to reveal legal compliance structures. |
| **Brewer, C. A. et al. / Viridis Project**<br>*Perceptually Uniform Colormaps* | Linear color gradients (Viridis, Cividis) maintain equal perceptual steps and preserve intelligibility for color-vision deficiencies. | Mandated across continuous heatmaps, price choropleths, and density layers; rainbow palettes are prohibited. |
| **Airbnb Design System (2024)**<br>*Cereal Design Tokens & Spatial Layout* | Dual-pane layout (left: filterable cards and statistics; right: interactive sticky map) provides immediate cognitive spatial binding. | Direct template for the dashboard UI architecture: fluid grid, rounded cards, elevation levels, and typography hierarchy. |

---

## 3. Proposed Solution

### 3.1 Approach

The application will be developed as a modular Python application leveraging **Plotly Dash** with a strict separation of concerns, structured under `src/new_york_airbnb/`:
1. **Figma-First Prototype**: An initial UI/UX kit and component specification created in Figma, specifying typography scale, color tokens (Airbnb Coral `#FF385C`, Fog `#F7F7F7`, Charcoal `#222222`, Hof `#484848`), card layouts, map controls, and statistical widget containers.
2. **Dual-Pane Airbnb Architecture**:
   - **Header & Search Bar**: Compact filter bar featuring Borough pills, Room Type segmented buttons, Price range slider with logarithmic toggle, and Minimum Nights filter.
   - **Main Left Pane (Analytical & Listing Deck)**:
     - *Summary KPI Strip*: Total listings, median price, % long-term compliant (≥30 nights), average rating.
     - *Listing Micro-Cards*: Virtualized or paginated listing cards showing photo thumbnail/placeholder, rating badge, price, room type, and borough.
     - *Statistical Deep-Dive Drawer*: Tabbed Tufte analytical charts for distributional decomposition, borough small multiples, and regulatory impact.
   - **Main Right Pane (Interactive Geospatial Canvas)**:
     - MapLibre/Plotly vector map (`scatter_map` or mapbox tiles) with listing density clustering, custom SVG pin styling, hover cards, and bounding-box synchronization.
3. **Evaluation Criteria Direct Mapping**:
   - **Statistical Patterns & Adequacy (20%)**: Clear identification and interpretation of price skewness, spatial autocorrelation in Manhattan/Brooklyn, and regulatory shifts.
   - **Tufte Graphical Excellence (40%)**: Maximal data-ink ratio, sparklines, clean boxplots with visible IQR and outliers, dot plots, accessible colormaps, direct labeling without legends where possible.
   - **Dashboard Construction & Interactivity (30%)**: Bidirectional cross-filtering (filtering the map filters the charts, adjusting price filters updates map clusters) with sub-100ms response times.
   - **Presentation Polish & Clarity (10%)**: Professional Airbnb design system, clean typography, responsive layout, clear contextual narratives.
4. **Static Deployment to GitHub Pages**:
   - Because GitHub Pages serves static files only, the architecture uses **Dash + Clientside JS Static Export**: Python Dash/Plotly constructs the layout, initial figures, and design system, while interactive cross-filtering runs entirely in-browser via `dash.clientside_callback` JavaScript reading pre-processed JSON chunks. A build script exports the static HTML/JS/CSS bundle to `dist/` for automated GitHub Actions deployment to `gh-pages`.

### 3.2 Alternatives Considered

| Alternative | Pros | Cons | Reason for Rejection |
|-------------|------|------|----------------------|
| **Streamlit** | Fast prototyping, built-in components. | Full script re-execution on user action introduces latency; highly restrictive layout engine making Airbnb dual-pane system fidelity nearly impossible; high memory server overhead. | Rejected in favor of Plotly Dash for granular CSS control and client-side callback efficiency. |
| **Tableau Public / PowerBI** | Built-in hosting and fast chart generation. | Proprietary, non-reproducible black-box pipeline, cannot be customized to precise Airbnb design tokens, violates clean code and Python engineering constitution. | Rejected to ensure full open-source reproducibility and code-first control. |
| **Full React + Deck.gl + D3** | Maximum UI performance and native static compilation. | Diverges from user requirement to use Python Dash (`Vamos usar o Dash do plotly`); increases complexity for data science maintainers. | Rejected to adhere to user's explicit Python Dash stack preference. |
| **Vanilla Flask Server** | Requires a dedicated container/VM (e.g. Render/EC2). | Incompatible with zero-cost static hosting on GitHub Pages as requested (`deployar no github sites`). | Replaced by client-side static Dash architecture. |

### 3.3 Technical Design & Architecture

```
+--------------------------------------------------------------------------------------------------+
|                                    Airbnb-Inspired Top Navbar                                    |
| [Logo: NY Airbnb Open Data]    [Borough: All ▼]  [Room Type: All ▼]  [Price: $0-$1000] [LL18: All] |
+--------------------------------------------------------------------------------------------------+
|               LEFT PANE: Analytics & Cards (50% / 45%)             |   RIGHT PANE: Map (50% / 55%)   |
|                                                                    |                             |
|  +---------------------------------------------------------------+  |  +------------------------+  |
|  | KPI Strip: Active: 20,758 | Med: $125 | >=30N: 54% | ★: 4.68  |  |  |                        |  |
|  +---------------------------------------------------------------+  |  |  Interactive Vector    |  |
|                                                                    |  |  Map (MapLibre/Plotly)  |  |
|  [Tab: Overview & Cards]   [Tab: Tufte Statistical Insights]       |  |                        |  |
|                                                                    |  |  - Spatial Clustering   |  |
|  --- If Tab == Overview ---                                        |  |  - Price-scaled pins    |  |
|  +----------------------------------+ +--------------------------+ |  |  - Bounding box sync    |  |
|  | Card 1: East Village · Entire Apt| | Card 2: Williamsburg · Rm| |  |  - Custom Hovercard     |  |
|  | $180/night · ★ 4.9 (42 reviews)  | | $95/night · ★ 4.8        | |  |                        |  |
|  +----------------------------------+ +--------------------------+ |  |                        |  |
|                                                                    |  |                        |  |
|  --- If Tab == Statistical Insights (Tufte Principles) ---         |  |                        |  |
|  1. Price Skewness & Log-Distribution (KDE + Quartile Markers)     |  |                        |  |
|  2. Borough Small Multiples (Dot plots / stripped boxplots)        |  |                        |  |
|  3. Local Law 18 Discontinuity: Minimum Nights Step Function       |  |                        |  |
|  4. Price vs Availability vs Review Velocity Matrix                |  |                        |  |
+--------------------------------------------------------------------------------------------------+
```

#### Module Structure
```
src/new_york_airbnb/
├── __init__.py
├── data/
│   ├── __init__.py
│   ├── loader.py             # Deterministic ingestion & caching
│   ├── cleaner.py            # Data validation, type conversions, missing value handling
│   └── statistics.py         # Summary statistics, percentiles, KDE, clustering logic
├── components/
│   ├── __init__.py
│   ├── navbar.py             # Brand header and filter triggers
│   ├── filters.py            # Sliders, dropdowns, segmented toggles
│   ├── kpi_strip.py          # Minimalist KPI callouts
│   ├── map_view.py           # MapLibre/Plotly vector map canvas
│   ├── listing_deck.py       # Airbnb listing cards with micro-metrics
│   └── tufte_charts.py       # High data-to-ink ratio statistical charts
├── layout/
│   ├── __init__.py
│   └── app_layout.py         # Responsive dual-pane grid layout
├── callbacks/
│   ├── __init__.py
│   ├── cross_filters.py      # Bidirectional UI state synchronization
│   └── clientside.js         # Fast client-side JavaScript callbacks for static deployment
└── assets/
    ├── airbnb_theme.css      # Airbnb design tokens (typography, colors, elevation)
    └── favicon.ico
```

---

## 4. Requirements

### Functional Requirements

- [ ] **FR-1 (Geospatial Visualization)**: The dashboard MUST render an interactive map using `carto-positron` tiles (no API key required) displaying all 20,758 listings with high-contrast spatial clustering, viewport bounding box filtering, and zoom-dependent detail disclosure.
- [ ] **FR-2 (Multi-Dimensional Filtering)**: The dashboard MUST provide immediate cross-filtering by:
  - Borough (`neighbourhood_group`: Manhattan, Brooklyn, Queens, Bronx, Staten Island)
  - Room Type (`Entire home/apt`, `Private room`, `Shared room`, `Hotel room`)
  - Price Range ($0 to $1,000+ with logarithmic scaling toggle)
  - Minimum Nights (`All`, `<30 nights` [short-term], `≥30 nights` [long-term / LL18 compliant])
  - Rating range (★ 3.0 to ★ 5.0)
- [ ] **FR-3 (Tufte-Compliant Statistical Visualizations)**: The analytical tab MUST include:
  - *Figure 1: Price Density & Distribution*: Log-normal KDE curve overlaying a minimalist boxplot indicating Median, Q1, Q3, and 95th percentile, with no background gridlines or heavy borders.
  - *Figure 2: Borough Comparison Small Multiples*: Ordered Cleveland dot plot showing median prices with 95% confidence intervals across all five boroughs.
  - *Figure 3: Regulatory Impact Discontinuity*: Histogram of `minimum_nights` showing the prominent spike at 30 nights, annotated with Local Law 18 contextual markers.
  - *Figure 4: Review Frequency vs Price*: Binned hexbin or scatter density with perceptually uniform colormap (Cividis/Viridis).
- [ ] **FR-4 (Airbnb Design System Alignment)**: The UI MUST adhere to Airbnb design conventions:
  - Clean font hierarchy (Inter / system sans-serif mimicking Airbnb Cereal)
  - Card elevation on hover (`box-shadow: 0 6px 16px rgba(0,0,0,0.12)`)
  - Pill-shaped filter chips with active/inactive states
  - Dual-pane layout maintaining independent scroll on left pane and sticky map on right pane.
  - All UI labels, chart titles, narrative cards, and tooltips MUST be written in Portuguese (PT-BR), preserving NYC proper nouns (boroughs/neighborhoods).
- [ ] **FR-5 (Figma Design System)**: A Figma project MUST be created prior to implementation containing four structured frames: (1) Design Tokens (colors, typography, elevation shadows, spacing), (2) Desktop Dual-Pane Overview, (3) Desktop Tufte Statistical Insights Tab, and (4) Responsive Mobile Layout.
- [ ] **FR-6 (Client-Side Responsiveness)**: Filter callbacks MUST execute exclusively client-side via `dash.clientside_callback` JavaScript over pre-processed JSON data, eliminating server-roundtrip latency.
- [ ] **FR-7 (Static Build & GitHub Pages Deployment)**: The project MUST provide an automated GitHub Actions workflow to build the static dashboard bundle and deploy it to GitHub Pages (`gh-pages`).

### Non-Functional Requirements

- [ ] **NFR-1: Latency & Frame Rate**: Cross-filter updates on the map and statistical charts MUST complete in < 100ms on standard client devices.
- [ ] **NFR-2: Graphical Integrity & Accessibility**:
  - All bar charts MUST start at baseline zero.
  - Continuous color scales MUST use perceptually uniform, colorblind-safe palettes (Viridis, Cividis, Plasma). Rainbow colormaps are strictly forbidden.
  - Contrast ratios for text and graphical elements MUST meet WCAG 2.1 AA standards (minimum 4.5:1 for normal text).
- [ ] **NFR-3: Data-to-Ink Ratio**:
  - Elimination of heavy 3D projections, unnecessary border outlines, saturated decorative fills, and distracting background gridlines.
  - Integration of direct labels on data points where practical to eliminate remote legend lookups.
- [ ] **NFR-4: Clean Code & Architecture**:
  - 100% compliant with project constitution (`.specify/memory/constitution.md`).
  - Strict type annotations enforced by `mypy`.
  - Linting and formatting compliant with `ruff`.
  - Decoupled modules with >85% unit test coverage for data transformation and statistical routines.
- [ ] **NFR-5: Version Control Discipline**:
  - Staging MUST NEVER use `git add .` or `git add -A`; explicit file paths only.

---

## 5. Metrics & Evaluation

Success will be evaluated directly against the four assessment criteria:

### Criteria Breakdown

| Evaluation Dimension | Weight | Target / Measurement Method |
|----------------------|--------|-----------------------------|
| **1. Statistical Patterns & Adequacy** | 20% | Correct identification and visual representation of price skewness, spatial concentration, room-type pricing gradients, and Local Law 18 30-night discontinuity. Validated by statistical accuracy check (Q1/Median/Q3 values match source data). |
| **2. Tufte Principles of Graphical Excellence** | 40% | Zero chartjunk, data-to-ink ratio > 0.85 across static figures, baseline zero integrity on bar charts, perceptually uniform colorblind-safe palettes, clear micro/macro readings. Verified by visual audit checklist. |
| **3. Construction, Interactivity & Explanation** | 30% | Seamless bidirectional cross-filtering between map and analytical deck; contextual explanatory text boxes detailing statistical patterns; responsive client-side performance (<100ms filter latency). |
| **4. Presentation Organization & Polish** | 10% | Professional Airbnb-style visual design; clean typography hierarchy; complete Figma design spec; flawless GitHub Pages deployment. |

### Offline & Online Performance Metrics

| Metric | Baseline | Target | Measurement Method |
|--------|----------|--------|--------------------|
| **Initial Bundle Load Time** | N/A (new feature) | < 2.5s on 4G / broadband | Lighthouse audit on GitHub Pages URL |
| **Filter Interaction Latency** | ~450ms (server callback) | < 80ms (clientside JS) | Chrome DevTools Performance Trace |
| **Accessibility Score** | N/A | ≥ 95 / 100 | Lighthouse Accessibility Audit |
| **Unit Test Coverage** | 0% | ≥ 85% for `src/new_york_airbnb` | `pytest --cov=src` |

### Guardrail Metrics

- [ ] **No Data Leakage / Modification**: Raw dataset records (20,758) MUST remain untampered; all cleaning and transformations MUST be documented and idempotent.
- [ ] **No Unbounded Memory Leaks**: Map re-renders must properly reuse canvas contexts without leaking WebGL resources during rapid filtering.

---

## 6. Data Requirements

- **Primary Source**: New York Open Data 2024 Airbnb dataset (`20,758` listings, 22 columns).
- **Core Attributes**:
  - Identifiers: `id` (int64), `name` (str), `host_id` (int64), `host_name` (str)
  - Location: `neighbourhood_group` (categorical: 5 boroughs), `neighbourhood` (categorical: 221 neighborhoods), `latitude` (float64), `longitude` (float64)
  - Property Specs: `room_type` (categorical: 4 types), `bedrooms` (int), `beds` (int), `baths` (float)
  - Economics & Rules: `price` (float64), `minimum_nights` (int64), `availability_365` (int64), `license` (str)
  - Performance: `number_of_reviews` (int64), `reviews_per_month` (float64), `rating` (float64)
- **Data Quality & Cleaning Pipeline**:
  - Price sanitization: Parse string currency characters if present and drop invalid `price <= 0` records during cleaning. Default visual chart ranges to the 99th percentile ($999/night) with an explicit UI toggle ("Incluir extremos > $999") and logarithmic scale option, while always reporting true global median and IQR.
  - Missing value imputation: Handle nulls in `reviews_per_month` (impute 0 for unreviewed properties), `rating` (mark as "New" or unrated), and `baths`/`bedrooms`.
  - Coordinate validation: Assert all latitudes are within NYC bounds (40.48 to 40.92) and longitudes within (-74.28 to -73.68).
- **Storage & Distribution Format**:
  - Processed and filtered data saved as an optimized Apache Arrow / Parquet file (`data/processed/ny_airbnb_2024.parquet`) and static GeoJSON/JSON partitions for rapid client-side loading.

---

## 7. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| **Browser WebGL Overload with 20k Map Markers** | High | High | Implement spatial clustering in MapLibre/Plotly; render cluster centroids at high zoom levels and individual pins only when zoom level ≥ 14 or when viewport subset < 1,000 points. |
| **Hosting Python Dash on Static GitHub Pages** | High | High | Compile Dash via Pyodide / WebAssembly or export client-side Dash bundle consuming pre-rendered JSON / Parquet static endpoints. Verify local build via `gh-pages` test deployment before production. |
| **Extreme Outliers Distorting Tufte Boxplots** | High | Medium | Use robust statistical scaling: show median and interquartile range (IQR) prominently; offer toggle between linear and logarithmic scale; annotate 99th percentile ($999). |
| **Visual Inconsistency with Airbnb Design System** | Med | Medium | Create comprehensive Figma component library first with tokenized variables (colors, typography, spacing) before writing HTML/CSS. |

---

## 8. Dependencies

- **Data & Computation**: Python 3.13, `pandas >= 3.1.1`, `numpy >= 2.5.5`, `scikit-learn >= 1.9.1`, `pyarrow`
- **Visualization & UI**: `dash >= 2.18.0`, `plotly >= 7.2.0`, `dash-bootstrap-components` or custom modular CSS
- **Design & Prototyping**: Figma MCP Server / REST API integration
- **Static Deployment**: Pyodide / Dash-WASM / GitHub Pages GitHub Actions workflow
- **Quality & Governance**: `pytest`, `ruff`, `mypy`, `black`, `isort`

---

## 9. Rollout Plan

- **Phase 1: Figma Design & Token Specification**
  - Create Figma project file containing the complete Airbnb-style UI system: top navigation, filter components, dual-pane layout, Tufte statistical charts, and color tokens.
- **Phase 2: Data Engineering & Clean Architecture Core**
  - Implement `data/loader.py`, `data/cleaner.py`, and `data/statistics.py` in `src/new_york_airbnb/`.
  - Validate statistical calculations (price quantiles, borough small multiples, Local Law 18 discontinuity metrics) with unit tests.
- **Phase 3: Component Development & Tufte Visualizations**
  - Build MapLibre/Plotly map with clustering and custom pin styles.
  - Implement the four Tufte statistical charts with zero chartjunk and high data-ink ratio.
  - Assemble the dual-pane Dash layout with custom Airbnb CSS.
- **Phase 4: Client-Side Callbacks & Static Optimization**
  - Implement bidirectional filtering via Dash client-side callbacks (`clientside_callback`).
  - Optimize data payload to compressed Parquet/JSON for fast initial load.
- **Phase 5: GitHub Pages CI/CD & Acceptance Validation**
  - Configure GitHub Actions workflow `.github/workflows/deploy.yml`.
  - Deploy to GitHub Pages and verify against all four evaluation criteria.

---

## 10. Acceptance Criteria

- [ ] **AC-1 (Dataset Ingestion & Statistics)**: Data pipeline successfully processes all 20,758 rows, computing exact price quantiles (Median $125, Q1 $80, Q3 $199) and Local Law 18 30-night minimum statistics.
- [ ] **AC-2 (Tufte Principles Compliance)**:
  - KDE & Boxplot chart displays median and IQR with clean axes and no background clutter.
  - All bar charts maintain true zero baseline.
  - Color palettes use perceptually uniform colormaps (Viridis/Cividis).
- [ ] **AC-3 (Interactive Map & Cross-Filtering)**:
  - Interactive map displays clustered points, responding to borough and price filters in <100ms.
  - Selecting a borough highlights the area and updates both summary metrics and analytical charts.
- [ ] **AC-4 (Airbnb UI Polish & Figma Design)**:
  - Figma design project is created and documented with matching color tokens and dual-pane layout.
  - Live dashboard visually matches the Airbnb design specification with clean typography, elevation, and responsive cards.
- [ ] **AC-5 (Static GitHub Pages Deployment)**:
  - Dashboard is successfully built and deployed via GitHub Actions to GitHub Pages, functioning without a live backend server.
- [ ] **AC-6 (Code Quality & Constitution Alignment)**:
  - Passes all `ruff` linting and `mypy` strict type checks.
  - 100% of Git operations use explicit file paths (`git add <file>`); zero instances of `git add .` or `git add -A`.

---

## 11. Open Questions

None at this time; all critical architectural and design decisions have been clarified.
