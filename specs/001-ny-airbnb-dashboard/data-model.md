# Data Model: New York Airbnb 2024 Dashboard

**Feature**: `001-ny-airbnb-dashboard`  
**Source Dataset**: `~/Downloads/new-york-dataset.zip` (20,758 raw records, 22 columns)

---

## 1. Entities

### 1.1 `Listing` (Cleaned & Enriched Record)

| Field | Type | Constraints / Validation | Description |
|-------|------|--------------------------|-------------|
| `id` | `int64` | Unique, non-null | Airbnb listing identifier |
| `name` | `str` | Non-empty, trimmed | Listing title |
| `neighbourhood_group` | `str` | Enum: `Manhattan`, `Brooklyn`, `Queens`, `Bronx`, `Staten Island` | NYC Borough |
| `neighbourhood` | `str` | Non-null | Specific NYC neighborhood |
| `latitude` | `float64` | `[40.48, 40.92]` | WGS84 Latitude |
| `longitude` | `float64` | `[-74.28, -73.68]` | WGS84 Longitude |
| `room_type` | `str` | Enum: `Entire home/apt`, `Private room`, `Shared room`, `Hotel room` | Rental category |
| `price` | `float64` | `> 0.0` | Nightly price in USD |
| `is_extreme_outlier` | `bool` | `price > 999.0` | Flag for >P99 listings |
| `minimum_nights` | `int64` | `>= 1` | Minimum required stay |
| `stay_regime` | `str` | `"Curta (<30 noites)"` or `"Longa (>=30 noites)"` | Local Law 18 segmentation |
| `number_of_reviews` | `int64` | `>= 0` | Cumulative review count |
| `reviews_per_month` | `float64` | `>= 0.0` (nulls imputed to `0.0`) | Monthly review velocity |
| `availability_365` | `int64` | `[0, 365]` | Days available per year |
| `rating` | `float64 \| null` | `[1.0, 5.0]` or `null` | Parsed numeric star rating (`"No rating"` / `"New"` → `null`) |
| `bedrooms` | `int \| null` | `>= 0` or `null` | Parsed bedroom count (`"Studio"` → `0`) |
| `beds` | `int64` | `>= 0` | Bed count |
| `baths` | `float \| null` | `>= 0.0` or `null` | Parsed bathroom count |

### 1.2 `FilterState` (Client-Side Dashboard State)

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `boroughs` | `list[str]` | `[]` (all) | Selected `neighbourhood_group` values |
| `room_types` | `list[str]` | `[]` (all) | Selected `room_type` values |
| `price_range` | `[float, float]` | `[0, 999]` | Min/Max nightly price filter |
| `include_outliers` | `bool` | `false` | Whether `price > 999` is included |
| `scale_mode` | `"linear" \| "log"` | `"linear"` | Axis scaling for price distribution |
| `stay_regime` | `"all" \| "short" \| "long"` | `"all"` | Local Law 18 stay filter (`<30` vs `>=30`) |
| `min_rating` | `float` | `0.0` | Minimum star rating threshold |
| `map_bounds` | `dict \| null` | `null` | Optional `{north, south, east, west}` viewport sync |

### 1.3 `SummaryMetrics` (Derived KPI Strip & Statistical Outputs)

- `total_listings`: Count of filtered listings
- `median_price`: 50th percentile of filtered `price`
- `q1_price`, `q3_price`: 25th and 75th percentiles
- `pct_long_term`: Percentage of filtered listings with `minimum_nights >= 30`
- `avg_rating`: Mean numeric `rating` across rated filtered listings

---

## 2. State Transitions & Data Flow

1. **Ingestion (`loader.py`)**: Reads raw CSV/ZIP deterministically; validates column schema.
2. **Sanitization (`cleaner.py`)**: Drops `price <= 0` and out-of-bounds coordinates; parses `rating`, `bedrooms`, `baths`; derives `stay_regime` and `is_extreme_outlier`.
3. **Export (`build_static.py`)**: Serializes `Listing` records into columnar JSON (`assets/data/listings.json`) + precomputed global baseline stats (`assets/data/baseline_stats.json`) for fast <100ms client-side JS filtering.
