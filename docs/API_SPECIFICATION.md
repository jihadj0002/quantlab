# API Specification

v0.1.0 ships a server-rendered interface first. On **Day 30**, Django REST Framework exposes the
**same application services** used by the views, under `/api/v1/`. The API must never re-implement
calculation logic.

## Planned endpoints

```
/api/v1/datasets/
/api/v1/datasets/<id>/versions/
/api/v1/engines/
/api/v1/experiments/
/api/v1/experiments/<id>/results/
/api/v1/finance/assets/
/api/v1/finance/forecasts/
/api/v1/finance/scenarios/
/api/v1/finance/backtests/
```

## Principles

- Endpoints invoke the same services as the Django views.
- Session/token authentication and permissions.
- Pagination on collections.
- Structured error responses with stable codes (validation, not found, permission, engine failure,
  data quality, job timeout, provider failure, insufficient data).
- Results use the standard engine result envelope (see `docs/ENGINE_INTERFACE.md`).

## Error shape

```json
{
  "error": {
    "code": "insufficient_data",
    "message": "At least 30 observations are required.",
    "details": {}
  }
}
```

Internal exception details are logged with a correlation id and never returned raw.

## Future

A React + TypeScript frontend (v0.3) will consume these endpoints. Because views and API share the
same services and result envelopes, the migration is mechanical.
