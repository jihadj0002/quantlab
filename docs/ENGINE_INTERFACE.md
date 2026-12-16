# Engine Interface

Every engine follows one execution convention and returns one structured result envelope.

## Base contract (conceptual)

```python
class EngineInterface:
    def validate(self, inputs, parameters): ...
    def execute(self, inputs, parameters): ...
    def get_metadata(self): ...
```

An implementation:

```python
class DescriptiveStatisticsEngine(EngineInterface):
    def get_metadata(self):
        return {
            "name": "descriptive_statistics",
            "version": "1.0.0",
            "category": "statistics",
        }
```

## Standard result envelope

```json
{
  "status": "success",
  "engine": "statistics",
  "operation": "descriptive_statistics",
  "version": "1.0.0",
  "inputs": { "dataset_id": "dataset_001", "column": "close" },
  "parameters": {},
  "results": {
    "mean": 100.5,
    "median": 99.8,
    "standard_deviation": 4.2,
    "variance": 17.64
  },
  "metadata": {
    "sample_size": 100,
    "missing_values": 0,
    "timing_ms": 3.1
  },
  "warnings": [],
  "reproducibility": {}
}
```

## Result envelope fields

| Field | Meaning |
|---|---|
| `status` | `success` or `error` |
| `engine` | Engine name |
| `operation` | Operation name |
| `version` | Engine/operation version (result schemas are versioned) |
| `inputs` | Input references (dataset/version/columns) |
| `parameters` | Normalized parameters |
| `results` | Computed values (never hardcoded) |
| `metadata` | Sample size, missing values, timing |
| `warnings` | Non-fatal advisories (e.g. low sample size) |
| `reproducibility` | Hashes, seeds, versions |

## Typed errors

Validation and computation failures raise typed errors (validation, not found, engine failure, data
quality, timeout). Views translate them into friendly messages; the API returns structured errors.
Raw exceptions and internal details are never shown to users.

## Minimum quality bar

No engine operation is "complete" until it has: documented input requirements, documented output
format, input validation, numerical correctness tests, error handling, and at least one executable
example.

## Parameter/output schemas

Each operation declares a parameter schema (used to generate UI forms) and an output schema (used to
render results and build charts). Schemas are part of the registry metadata.
