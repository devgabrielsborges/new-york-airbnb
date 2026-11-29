# Project Plan: Interactive New York Airbnb 2024 Open Data Dashboard

**Created**: 2026-11-29  
**Lead**: devgabrielsborges  
**Status**: Planning  
**Related Spec**: [NYABNB-001](./spec.md)

---

## 1. Objective

Deliver an interactive, Airbnb-styled Plotly Dash analytical dashboard for the New York Open Data 2024 Airbnb dataset (20,758 listings), prototyped first in Figma, grounded in Edward Tufte's principles of graphical excellence, and deployed as a zero-backend static web application on GitHub Pages.

## 2. Background

Exploratory analysis (`notebooks/1_eda.ipynb`) revealed that NYC's 2024 accommodation market exhibits severe price skewness (median $125, mean $187.78, P99 $999), intense geographic concentration in Manhattan and Brooklyn (76% of inventory), and a structural discontinuity at 30 minimum nights driven by Local Law 18. Existing notebooks lack interactivity, spatial cross-filtering, and publication-grade visual clarity. This project transforms those findings into a reproducible, clean-architecture Python package and static web dashboard.

## 3. Success Criteria

| Criterion | Metric | Target | How Measured |
|-----------|--------|--------|--------------|
| **Statistical & Visual Accuracy (20%)** | Median / IQR / LL18 share accuracy | 100% match to source data | `pytest` statistical unit tests |
| **Tufte Graphical Excellence (40%)** | Chartjunk & palette compliance | 0 chartjunk; 100% Viridis/Cividis & zero-baseline bars | Visual audit against Principle IV |
| **Interactivity & Performance (30%)** | Client-side filter latency | `< 100ms` per filter update | Chrome DevTools Performance trace |
| **Bundle Load & Accessibility (10%)** | Lighthouse Accessibility & Load | Score `>= 95`, Load `< 2.5s` | Lighthouse audit on GitHub Pages |
| **Code Quality & Coverage** | Unit test coverage & static checks | `>= 85%` coverage; 0 `ruff`/`mypy` errors | `pytest --cov`, `ruff`, `mypy` |

## 4. Scope

### In Scope

- **Figma Design System**: 4 structured frames (Design Tokens, Desktop Dual-Pane Overview, Desktop Tufte Statistical Tab, Mobile Responsive Layout) created via Figma MCP.
- **Data Pipeline (`src/new_york_airbnb/data/`)**: Deterministic loading, cleaning (`price <= 0` removal, coordinate validation, rating/bedroom parsing), and columnar JSON export (`contracts/dashboard_data_contract.json`).
- **Airbnb-Styled Dash UI (`src/new_york_airbnb/components/`, `layout/`, `assets/`)**: Portuguese (PT-BR) interface with dual-pane layout, KPI strip, listing micro-cards, OpenStreetMap clustered map (`open-street-map`), and 4 Tufte statistical charts with narrative explanations.
- **Clientside Interactivity (`callbacks/`)**: Sub-100ms JavaScript `clientside_callback` cross-filtering and outlier toggle (`"Incluir extremos > $999"`).
- **Static Export & CI/CD**: `build_static.py` + GitHub Actions workflow deploying `dist/` to GitHub Pages.

### Out of Scope

- Live backend Python server hosting (Render/Fly.io/EC2) or real-time database connections.
- User authentication, host login, or booking transactions.
- Predictive ML price-estimation model training (focus is descriptive/explanatory visual analytics).

## 5. Approach

### 5.1 Technical Approach

- **Architecture**: Clean layered architecture under `src/new_york_airbnb/` strictly separating `data/` (ingestion, cleaning, statistics), `components/` (pure Plotly figure builders & Dash HTML components), `layout/` (Airbnb dual-pane grid), `callbacks/` (JS `clientside_callback` cross-filtering), and `assets/` (CSS tokens + columnar JSON). See [research.md](./research.md) and [data-model.md](./data-model.md).
- **Key Visualization Methods**:
  1. Log/Linear KDE + minimalist boxplot with direct quartile annotations.
  2. Ordered Cleveland dot plot with IQR range bars for the 5 NYC boroughs.
  3. Zero-baseline histogram with Local Law 18 (`30 noites`) discontinuity annotation.
  4. 2D binned density scatter (`Cividis`) for Price vs. Review Velocity.
  5. Clustered `go.Scattermap` using `open-street-map` tiles (no API token required).
- **Technology Choices**: Python `>=3.13`, `dash >= 2.18.0`, `plotly >= 7.2.0`, `pandas >= 3.1.1`, `numpy >= 2.5.5`, modular CSS, and GitHub Actions for static `gh-pages` deployment.

### 5.2 Constitution Check (Pre- & Post-Design Gate)

- **Principle I (Reproducibility)**: PASSED — Deterministic pipeline, pinned `uv.lock`, explicit P99 (`$999`) & LL18 definitions.
- **Principle II (Clean Code & Architecture)**: PASSED — All reusable logic placed in `src/new_york_airbnb/`; `notebooks/1_eda.ipynb` remains strictly exploratory.
- **Principle III (Python Standards)**: PASSED — `ruff`, `mypy`, docstrings, and vectorized `pandas`/`numpy` enforced.
- **Principle IV (Tufte DataViz Integrity)**: PASSED — Zero-baseline bars, Viridis/Cividis colormaps, no chartjunk, direct labeling.
- **Principle V (Git Discipline)**: PASSED — Explicit file staging (`git add <path>`) only; `git add .` and `git add -A` strictly prohibited.

## 6. Phases & Milestones

### Phase 1: Design & Data Foundation — Day 1

| Task | Owner | Estimate | Status | Depends On |
|------|-------|----------|--------|------------|
| Create Figma project (Tokens, Overview, Tufte Tab, Mobile) | Lead | 0.5 day | Not Started | — |
| Add `dash` dependency via `uv add dash` | Lead | 0.1 day | Not Started | — |
| Implement `data/loader.py`, `cleaner.py`, `statistics.py` & unit tests | Lead | 0.5 day | Not Started | — |
| Generate columnar JSON payload matching contract | Lead | 0.2 day | Not Started | `cleaner.py` |

**Exit criteria**: Figma frames approved; `pytest` data tests pass with `>=85%` coverage; valid `listings.json` generated.

### Phase 2: Dash UI, Tufte Charts & Clientside Interactivity — Day 2

| Task | Owner | Estimate | Status | Depends On |
|------|-------|----------|--------|------------|
| Implement `assets/airbnb_theme.css` from Figma tokens | Lead | 0.3 day | Not Started | Figma Tokens |
| Build `tufte_charts.py` (4 statistical figures + PT-BR narratives) | Lead | 0.5 day | Not Started | `statistics.py` |
| Build `map_view.py`, `kpi_strip.py`, `listing_deck.py`, `filters.py` | Lead | 0.5 day | Not Started | `airbnb_theme.css` |
| Implement `callbacks/clientside.js` for `<100ms` cross-filtering | Lead | 0.5 day | Not Started | Components |

**Exit criteria**: Local Dash app runs end-to-end with bidirectional map/chart cross-filtering in PT-BR.

### Phase 3: Static Build, Quality Gates & GitHub Pages — Day 3

| Task | Owner | Estimate | Status | Depends On |
|------|-------|----------|--------|------------|
| Implement `build_static.py` to export static bundle to `dist/` | Lead | 0.4 day | Not Started | Phase 2 |
| Configure `.github/workflows/deploy.yml` for GitHub Pages | Lead | 0.2 day | Not Started | `build_static.py` |
| Run `ruff`, `mypy`, `pytest`, and local `dist/` HTTP verification | Lead | 0.2 day | Not Started | `build_static.py` |

**Exit criteria**: Static bundle in `dist/` passes all scenarios in [quickstart.md](./quickstart.md) and deploys cleanly to GitHub Pages.

## 7. Risks

| Risk | Likelihood | Impact | Mitigation | Owner |
|------|------------|--------|------------|-------|
| Dash static `_dash-layout` / `_dash-dependencies` fetch paths break on GitHub Pages subpath | High | High | Use relative asset paths + inline `fetch()` interceptor in `build_static.py` tested via `http.server` | Lead |
| 20k markers lag in browser map | High | High | Enable MapLibre `cluster=True` on `go.Scattermap` and filter arrays in typed JS | Lead |
| Extreme outliers (`>$999`) distort default charts | High | Medium | Default cap at P99 (`$999`) with `"Incluir extremos > $999"` toggle and log switch | Lead |

## 8. Dependencies

| Dependency | Type | Owner | Status | Impact if Delayed |
|-----------|------|-------|--------|-------------------|
| `~/Downloads/new-york-dataset.zip` | Data | Local | Available | Blocks data export |
| Figma MCP Server | Design Tool | MCP | Available | Blocks Figma-first prototype |
| `dash` package in `pyproject.toml` | Library | PyPI / `uv` | Pending install | Blocks UI implementation |
| GitHub Pages repository settings | Infra | GitHub | Pending | Blocks final public URL |

## 9. Resources

| Role | Person | Allocation | Duration |
|------|--------|------------|----------|
| Data Scientist & Full-Stack Dash Engineer | devgabrielsborges | 100% | Phases 1–3 |

### Infrastructure

| Resource | Specification | Cost | Duration |
|----------|--------------|------|----------|
| GitHub Pages | Static CDN hosting | $0 (Free) | Ongoing |

## 10. Communication

- **Decision log**: Recorded in [research.md](./research.md) and [spec.md](./spec.md) `## Clarifications`.
- **Validation**: Verified via [quickstart.md](./quickstart.md).

## 11. Definition of Done

- [ ] Figma project created with all 4 frames matching Airbnb design tokens
- [ ] All acceptance criteria in [spec.md](./spec.md) (`AC-1` through `AC-6`) met
- [ ] Unit tests passing (`pytest` `>=85%` coverage)
- [ ] `ruff` and `mypy` passing with zero errors
- [ ] Static GitHub Pages deployment live and verified via [quickstart.md](./quickstart.md)
- [ ] All commits staged using explicit file paths only (never `git add .` or `git add -A`)
