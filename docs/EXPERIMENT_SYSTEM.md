# Experiment System

An experiment is a **reproducible research operation**, not just a calculation.

## Lifecycle

`Draft → Queued → Running → Completed / Failed / Cancelled`

A run stores:

- experiment reference,
- dataset version reference (id + version + checksum),
- engine / operation / version,
- normalized parameters,
- input snapshot / checksum,
- start/end timestamps and duration,
- status,
- result envelope,
- artifacts (inputs, outputs, metadata),
- error message (on failure),
- reproducibility hash.

## Example configuration

```json
{
  "name": "BTC Statistical Analysis",
  "dataset": { "id": "dataset_001", "version": 1 },
  "engine": { "name": "statistics", "operation": "descriptive_statistics", "version": "1.0.0" },
  "parameters": { "column": "close", "include_skewness": true, "include_kurtosis": true }
}
```

## Execution pipeline

1. Validate the draft (dataset version exists, engine/operation registered, parameters valid).
2. Load the frame through `DatasetService`.
3. Execute the engine operation.
4. Persist result, duration, versions, and reproducibility hash.
5. Write artifacts (inputs, outputs, metadata) to `local_data/experiments/<id>/`.
6. Transition status and capture friendly failures.

## Comparison and reproduction

- Compare 2–5 runs side by side (config and numeric differences).
- Re-run any completed run with identical inputs, producing a new run with the same hash.
- Export results as JSON and CSV.

## Reproducibility hash

The hash is computed over the dataset version + checksum, engine/operation/version, normalized
parameters, code revision and seed. Identical inputs must produce an identical hash. This is a
release gate (never cut).

## Jobs

`JobService` abstracts execution: initially synchronous with timeouts and guards; later Celery/Redis
without changing services. Jobs expose status, progress notes, cancellation and result references.
The UI polls `/jobs/<id>/`.
