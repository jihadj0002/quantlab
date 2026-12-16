# Database Design

The relational database is **Sqlite** locally (timezone-aware, UTC internally). It is organized by
responsibility into logical groups within one database.

## Groups

- **Platform:** users, workspaces, settings, audit records.
- **Dataset:** datasets, versions, columns, sources, imports.
- **Experiment:** experiments, runs, inputs, results, versions, engine registry.
- **Finance:** assets, listings, market observations, features, forecasts, scenarios, backtests.

## Core entities

| Model | Important fields |
|---|---|
| User | id, username, email |
| Workspace | id, name, description |
| WorkspaceMembership | workspace, user, role |
| Dataset | id, name, slug, description, type, status, workspace |
| DatasetVersion | dataset, version, schema, artifact path, checksum |
| DatasetColumn | dataset version, name, data type, unit, timezone, missing policy |
| DataSource | name, provider, configuration |
| DataImport | source, dataset, status, imported_at, row errors |
| Experiment | name, description, workspace |
| ExperimentRun | experiment, status, started_at, completed_at, hash |
| ExperimentInput | run, dataset version, parameters |
| ExperimentResult | run, output, metadata |
| EngineRegistry | engine name, category, version, schemas |
| ChartConfig / SavedVisualization | type, options, source result |
| Report | name, file reference |
| AuditLog | user, action, timestamp, correlation id |

## Finance entities

| Model | Important fields |
|---|---|
| AssetType | name |
| Asset | name, symbol, category, description, archived |
| Exchange | name, code, timezone |
| InstrumentListing | asset, exchange, ticker, listing status |
| MarketObservation | listing, interval, timestamp, OHLCV, source, quality flags |
| FeatureDefinition | name, formula, configuration, version |
| FeatureDataset | asset, definition, dataset version, artifact |
| Forecast / ForecastResult | model, asset, horizon, target, predicted value, interval |
| ForecastEvaluation | forecast, actual, error metrics |
| Strategy / Backtest / BacktestTrade | strategy config, run, simulated trades |
| TradeCandidate | asset, classification, reasons |

## Design rules

1. **Separate asset metadata from observations.** Never add a column per asset.
2. **Version datasets.** Experiments reference exact versions; old versions remain readable.
3. **Store timestamps consistently.** Timezone-aware, UTC internally.
4. **Appropriate numeric precision.** Decimals where exact money matters; arrays for science.
5. **No huge arrays in JSON.** Store Parquet/NumPy artifacts with metadata and checksums.
6. **Preserve source lineage.** Provider, import batch, source timestamp, quality flags.
7. **Enforce observation identity.** Unique on (listing, interval, timestamp).

## Migrations

- No destructive migrations without a backup (`make backup`).
- Migrations are committed with the day's work and must never be left uncommitted.
