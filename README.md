# New York Airbnb 2024 — Dashboard Interativo

Dashboard analítico interativo construído com **Plotly Dash**, **CSS modular** e **OpenStreetMap**, inspirado no *Design System* do Airbnb e fundamentado nos princípios de excelência gráfica de **Edward Tufte**, com deploy estático para **GitHub Pages**.

## Destaques

- **Protótipo no Figma**: [NY Airbnb 2024 Dashboard (Figma)](https://www.figma.com/design/r1eMQ8sSypQJX76NtSYHjp) com tokens de design, visão *dual-pane* desktop, aba Tufte e layout responsivo mobile.
- **Excelência Gráfica de Tufte**: Alta razão *data-to-ink*, eliminação de *chartjunk*, linha de base zero em gráficos de barras, paletas acessíveis (`Cividis`/`Viridis`) e anotações diretas de mediana, IQR e impacto da **Lei Local 18** (pico em 30 noites).
- **Arquitetura Limpa**: Separação estrita entre ingestão/limpeza (`src/new_york_airbnb/data/`), componentes visuais (`components/`), layout (`layout/`), filtragem *client-side* em `<100ms` (`assets/clientside_engine.js`) e exportação estática (`build_static.py`).

## Como Executar Localmente

```bash
uv sync
uv run python -m new_york_airbnb.app
```

Acesse `http://127.0.0.1:8050`.

## Build Estático (GitHub Pages)

```bash
uv run python -m new_york_airbnb.build_static
python3 -m http.server 8080 --directory dist
```

## Qualidade & Testes

```bash
uv run ruff check src/ tests/
uv run mypy src/
uv run pytest tests/
```
