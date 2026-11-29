---
description: "Task list for Interactive New York Airbnb 2024 Open Data Dashboard"
---

# Tasks: Interactive New York Airbnb 2024 Open Data Dashboard

**Input**: Design documents from `/specs/001-ny-airbnb-dashboard/`  
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/dashboard_data_contract.json`, `quickstart.md`

**Format**: `- [ ] [TaskID] [P?] [Story?] Description with exact file path`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize modular Python package layout, dependencies, and static quality checks.

- [X] T001 Create modular package directories (`data/`, `components/`, `layout/`, `callbacks/`, `assets/data/`) under `src/new_york_airbnb/`
- [X] T002 Add `dash>=2.18.0` and `pyarrow` dependencies via `uv add` in `pyproject.toml` and `uv.lock`
- [X] T003 [P] Configure `ruff` and `mypy` strict type-checking rules in `pyproject.toml`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish the Figma design system, deterministic data pipeline, and columnar JSON contract before UI stories begin.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T004 Create Figma design project with 4 structured frames (`01 - Design Tokens`, `02 - Desktop Dual-Pane Overview`, `03 - Desktop Tufte Statistical Insights`, `04 - Mobile Responsive Layout`) via Figma MCP
- [X] T005 Implement deterministic dataset loader in `src/new_york_airbnb/data/loader.py`
- [X] T006 Implement data sanitization (`price <= 0` removal, NYC coordinate bounds, `rating`/`bedrooms`/`baths` parsing, Local Law 18 `stay_regime` and `is_extreme_outlier` flags) in `src/new_york_airbnb/data/cleaner.py`
- [X] T007 [P] Implement statistical summary & quantile calculator (Median, Q1, Q3, P99 `$999`, borough IQR, Local Law 18 share) in `src/new_york_airbnb/data/statistics.py`
- [X] T008 Implement columnar JSON exporter matching `contracts/dashboard_data_contract.json` to `src/new_york_airbnb/assets/data/listings.json` in `src/new_york_airbnb/data/exporter.py`
- [X] T009 [P] Write unit tests for loader, cleaner, statistics, and JSON contract validation in `tests/test_data_pipeline.py`

**Checkpoint**: Foundation ready — Figma tokens defined, data cleaned, `listings.json` exported, and `tests/test_data_pipeline.py` passing.

---

## Phase 3: User Story 1 - Airbnb Dual-Pane Overview & Interactive Map (Priority: P1) 🎯 MVP

**Goal**: Deliver the PT-BR Airbnb-styled dual-pane dashboard with sticky filter bar, KPI strip, paginated listing cards, and clustered OpenStreetMap map operating via `<100ms` client-side callbacks.

**Independent Test**: Run `uv run python -m new_york_airbnb.app`, open `http://127.0.0.1:8050`, filter by Borough/Room Type/Price, and verify KPIs, listing cards, and OpenStreetMap clusters update in `<100ms`.

- [X] T010 [P] [US1] Implement Airbnb design tokens, typography scale, pill filters, card elevation, and dual-pane responsive CSS in `src/new_york_airbnb/assets/airbnb_theme.css`
- [X] T011 [P] [US1] Implement top brand header and multi-dimensional filter controls (Borough, Room Type, Price range, Minimum Nights LL18 toggle, Rating, Outliers toggle) in `src/new_york_airbnb/components/navbar.py`
- [X] T012 [P] [US1] Implement minimalist PT-BR KPI strip component (Anúncios Ativos, Mediana de Preço, % Longa Estadia ≥30d, Avaliação Média) in `src/new_york_airbnb/components/kpi_strip.py`
- [X] T013 [P] [US1] Implement paginated Airbnb listing micro-cards component in `src/new_york_airbnb/components/listing_deck.py`
- [X] T014 [P] [US1] Implement clustered `go.Scattermap` component (`open-street-map` tiles, Viridis/Cividis price encoding, zero API key) in `src/new_york_airbnb/components/map_view.py`
- [X] T015 [US1] Assemble dual-pane responsive app layout with tabs (`Visão Geral` and `Insights Estatísticos`) in `src/new_york_airbnb/layout/app_layout.py`
- [X] T016 [US1] Implement `<100ms` client-side JS filtering over `listings.json` for KPIs, listing cards, and map markers in `src/new_york_airbnb/callbacks/clientside.js`
- [X] T017 [US1] Register Dash `clientside_callback` bindings in `src/new_york_airbnb/callbacks/cross_filters.py` and wire entry point in `src/new_york_airbnb/app.py`

**Checkpoint**: User Story 1 (MVP) is fully functional and testable locally in PT-BR.

---

## Phase 4: User Story 2 - Tufte Statistical Insights & Narrative Explanations (Priority: P2)

**Goal**: Deliver the 4 Tufte-compliant analytical visualizations and Portuguese (PT-BR) statistical narrative cards in the `Insights Estatísticos` tab, synchronized with global filters.

**Independent Test**: Switch to `Insights Estatísticos`, toggle `"Incluir extremos > $999"` and Linear/Log scale, and verify all 4 charts and narrative takeaways update dynamically with zero chartjunk and true zero baselines.

- [X] T018 [P] [US2] Implement 4 pure Tufte figure builders (Price KDE + minimalist boxplot, Ordered Borough Cleveland dot plot with IQR, Zero-baseline Minimum Nights LL18 histogram, Price vs. Review Velocity `Cividis` density) in `src/new_york_airbnb/components/tufte_charts.py`
- [X] T019 [P] [US2] Implement PT-BR contextual statistical narrative cards explaining skewness, Manhattan/Brooklyn dominance, and Local Law 18 in `src/new_york_airbnb/components/narrative_panel.py`
- [X] T020 [US2] Integrate `tufte_charts` and `narrative_panel` into the `Insights Estatísticos` tab in `src/new_york_airbnb/layout/app_layout.py`
- [X] T021 [US2] Extend client-side JS callbacks to dynamically update all 4 Tufte charts and narrative metrics from `FilterState` in `src/new_york_airbnb/callbacks/clientside.js` and `src/new_york_airbnb/callbacks/cross_filters.py`
- [X] T022 [P] [US2] Write unit tests verifying Tufte graphical integrity (zero-baseline bar charts, `Cividis`/`Viridis` colorscales, transparent backgrounds, no chartjunk gridlines) in `tests/test_tufte_charts.py`

**Checkpoint**: User Stories 1 and 2 work seamlessly together with bidirectional cross-filtering.

---

## Phase 5: User Story 3 - Static Build & GitHub Pages Deployment (Priority: P3)

**Goal**: Compile the Dash application into a standalone zero-backend static bundle in `dist/` and automate deployment to GitHub Pages.

**Independent Test**: Run `uv run python -m new_york_airbnb.build_static`, serve `dist/` via `python3 -m http.server 8080 --directory dist`, and verify full dashboard functionality with zero Python backend.

- [X] T023 [US3] Implement static site builder exporting HTML shell, `_dash-layout`, `_dash-dependencies`, component suites, CSS/JS assets, and `fetch()` interceptor to `dist/` in `src/new_york_airbnb/build_static.py`
- [X] T024 [P] [US3] Create GitHub Actions CI/CD workflow for automated linting, testing, static build, and `gh-pages` deployment in `.github/workflows/deploy.yml`
- [X] T025 [P] [US3] Write integration test validating `dist/index.html`, static JSON routes, and relative asset paths in `tests/test_static_build.py`

**Checkpoint**: Static bundle builds cleanly and runs identically to the local Dash server.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final quality gates, documentation, and end-to-end quickstart validation.

- [X] T026 Run `uv run ruff check src/ tests/` and `uv run mypy src/` and resolve any lint or type issues
- [X] T027 Run `uv run pytest --cov=src tests/` and verify `>=85%` coverage across `src/new_york_airbnb/`
- [X] T028 Execute all validation scenarios (Scenarios A–D) in `specs/001-ny-airbnb-dashboard/quickstart.md`
- [X] T029 [P] Update `README.md` with project overview, Figma design link, local setup, and GitHub Pages deployment instructions

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately.
- **Foundational (Phase 2)**: Depends on Phase 1 — BLOCKS all user stories.
- **User Story 1 (Phase 3 - P1 MVP)**: Depends on Phase 2 completion.
- **User Story 2 (Phase 4 - P2)**: Depends on Phase 2 and integrates into `app_layout.py` and `clientside.js` from US1.
- **User Story 3 (Phase 5 - P3)**: Depends on US1 and US2 being functional for complete static export.
- **Polish (Phase 6)**: Depends on Phases 1–5 completion.

### Parallel Opportunities

```bash
# Phase 2 parallel tasks after loader/cleaner:
T007 (statistics.py) || T009 (test_data_pipeline.py)

# Phase 3 (US1) UI components in parallel:
T010 (airbnb_theme.css) || T011 (navbar.py) || T012 (kpi_strip.py) || T013 (listing_deck.py) || T014 (map_view.py)

# Phase 4 (US2) charts, narratives & tests in parallel:
T018 (tufte_charts.py) || T019 (narrative_panel.py) || T022 (test_tufte_charts.py)
```

---

## Implementation Strategy

1. **MVP First (Phases 1–3)**: Complete Setup, Foundational (Figma + Data Pipeline), and US1 (Dual-Pane Overview + OpenStreetMap) to establish a working interactive PT-BR dashboard.
2. **Analytical Depth (Phase 4 / US2)**: Add the 4 Tufte statistical figures and narrative insights.
3. **Static Deployment (Phase 5 / US3)**: Export static bundle to `dist/` and configure GitHub Actions for GitHub Pages.
4. **Git Discipline**: Stage every commit explicitly by file path (`git add <file>`) — NEVER use `git add .` or `git add -A`.
