# Frontend Architecture

v0.1.0 uses **server-rendered Django templates** with a shared component library, minimal vanilla
JavaScript, and Plotly figures built on the server.

## Principles

- No calculation logic in templates or JavaScript.
- Consistent visual language via design tokens.
- Server builds Plotly figures from structured results; the client renders them from embedded JSON.
- Every navigation entry resolves to a real page (placeholder pages initially) — no dead links.

## Template hierarchy

```
templates/
├── base/
│   ├── base.html              (document shell, static includes)
│   ├── layout.html            (sidebar + topbar + content block)
│   └── auth_base.html         (centered auth layout)
├── components/
│   ├── sidebar.html, topbar.html, page_header.html
│   ├── card.html, metric_card.html, table.html, pagination.html
│   ├── form_field.html, filter_bar.html, alert.html, empty_state.html
│   ├── badge.html, tabs.html, modal.html, chart_container.html
│   └── provenance_panel.html  (dataset version, engine version, hash, timestamps)
├── accounts/ workspace/ dashboard/ datasets/
├── mathematics/ statistics/ probability/ linear_algebra/ time_series/
├── experiments/ visualization/ finance/ reports/ errors/
```

## Navigation (SRS §18)

- Overview
- Datasets
- Mathematical Laboratory: Mathematics, Statistics, Probability, Linear Algebra, Numerical Methods, Optimization, Time Series
- Experiments
- Visualizations
- Financial Intelligence: Market Explorer, Features, Correlation, Risk, Forecasting, Scenarios, Backtesting, Opportunities, Data Sources
- Reports
- Settings

## Interaction states

Every list and form defines: loading, empty, success, validation error, permission error, server
error. Long operations use the job pattern: submit → job id → poll → result. Uploads show progress
and per-row validation errors. Charts show an empty state when no result exists.

## Charts

- Server-side figure builder returns typed chart configuration JSON.
- Shared `chart_container` handles sizing, titles, units, time axes, legend and export.
- Types introduced progressively: line, candlestick, volume, histogram, box, density, scatter with
  regression line, heatmap, forecast interval, fan chart, equity curve, drawdown.
- PNG export via Plotly; saved chart configurations reusable from the gallery.

## Frontend/backend contract

Pages and API consume the same structured result envelope (status, engine/operation/version, inputs,
results, metadata, warnings, timings, provenance). This keeps the future React migration mechanical.
