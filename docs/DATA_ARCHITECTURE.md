# Data Architecture

QuantLab uses a **hybrid storage** strategy: relational metadata in Sqlite, bulk numerical data in
Parquet/NumPy files under `local_data/`.

## Storage split

| Data | Storage |
|---|---|
| Users, workspaces, settings, audit | Sqlite |
| Dataset metadata, schemas, versions, imports | Sqlite |
| Normalized datasets, feature sets | Parquet under `local_data/datasets/` |
| Experiment inputs/outputs, artifacts | Sqlite metadata + files under `local_data/experiments/` |
| Forecast/scenario/backtest results | Sqlite summary + optional artifacts |
| Reports | `local_data/reports/` |
| Uploaded originals | `media/imports/` |
| Backups | `local_data/backups/` |

## Dataset lifecycle

1. **Acquire** — API, CSV, Excel, JSON, manual entry.
2. **Validate** — types, timestamps, duplicates, missing policy, size.
3. **Normalize** — consistent internal representation.
4. **Register** — metadata and source lineage.
5. **Persist** — a versioned Parquet artifact with schema and checksum.
6. **Expose** — through `DatasetService` to any engine or domain.
7. **Derive** — feature datasets with their own versions.

## Dataset interface

Engines receive plain numerical arrays / DataFrames, never Django model instances:

```python
dataset = DatasetService.get_version(dataset_id, version)
frame = dataset.get_frame(columns=["close", "volume"])
```

## Reproducibility keys

Every experiment, feature set, forecast, scenario and backtest stores:

- dataset id + version + artifact checksum,
- engine name + version,
- normalized parameters,
- code revision,
- execution timestamp,
- random seed (where applicable),
- a reproducibility hash.

Re-running identical inputs yields the same hash and, for deterministic engines, the same results.

## Directory convention

```
local_data/
├── datasets/<category>/<asset>/{raw,processed,features}/
├── experiments/<experiment_id>/{inputs,outputs,metadata.json}
├── models/
├── reports/
└── backups/
```
