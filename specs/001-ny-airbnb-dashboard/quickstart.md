# Quickstart Validation Guide: NY Airbnb 2024 Dashboard

**Feature**: `001-ny-airbnb-dashboard`  
**Related Plan**: [plan.md](./plan.md)  
**Data Model**: [data-model.md](./data-model.md)  
**Contract**: [contracts/dashboard_data_contract.json](./contracts/dashboard_data_contract.json)

---

## 1. Prerequisites

- Python `>=3.13` managed via `uv`
- Raw dataset available at `~/Downloads/new-york-dataset.zip`
- Environment synced:
  ```bash
  uv sync
  ```

## 2. Validation Scenarios

### Scenario A: Data Pipeline & Statistical Integrity
1. Run unit tests covering data loading, cleaning (`price <= 0` removal, coordinate bounds, rating parsing), and baseline statistics:
   ```bash
   uv run pytest tests/
   ```
2. **Expected Outcome**: All tests pass with `>= 85%` coverage; computed global median price matches `$125.00` and Local Law 18 (`>=30` nights) share matches `>50%`.

### Scenario B: Code Quality & Constitution Compliance
1. Run static type checking and linting:
   ```bash
   uv run ruff check src/ tests/
   uv run mypy src/
   ```
2. **Expected Outcome**: Zero lint or type errors.

### Scenario C: Local Dash Server & Interactive Verification
1. Run the Dash development server locally:
   ```bash
   uv run python -m new_york_airbnb.app
   ```
2. Open `http://127.0.0.1:8050` in a browser and verify:
   - Dual-pane Airbnb layout renders in Portuguese (PT-BR).
   - Map loads `open-street-map` tiles with clustered markers.
   - Filtering by Borough (`Manhattan`), Room Type, or toggling `"Incluir extremos > $999"` updates KPIs, listing cards, map markers, and all 4 Tufte charts in `< 100ms` via `clientside_callback`.

### Scenario D: Static Build & GitHub Pages Simulation
1. Generate the static bundle into `dist/`:
   ```bash
   uv run python -m new_york_airbnb.build_static
   ```
2. Serve `dist/` using a local static HTTP server (simulating GitHub Pages with zero Python backend):
   ```bash
   python3 -m http.server 8080 --directory dist
   ```
3. Open `http://127.0.0.1:8080` and verify all charts, maps, and cross-filters work identically without any server process.
