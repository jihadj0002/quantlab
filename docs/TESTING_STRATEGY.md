# Testing Strategy

A visually correct dashboard with incorrect mathematics is a failed product. Testing is a
first-class concern.

## Test pyramid

| Level | Coverage |
|---|---|
| Unit | Every engine operation against known values; parsers; validators; metric functions |
| Integration | Import → dataset service → engine → result persistence; experiment run; ingestion; forecast → evaluation |
| Application | Auth, permissions, uploads, experiment creation, chart generation, exports, error handling |
| Financial correctness | Chronological splits, no lookahead, missing observations, calendars, transaction costs, calibration, execution assumptions |
| Security | Parser rejection, upload attacks, path traversal, permission bypass, secret absence |
| Architecture | Import guard proving engines do not depend on Django/apps/domains |

## Minimum quality bar per engine operation

1. Documented input requirements.
2. Documented output format.
3. Input validation.
4. Numerical correctness tests (known values, parity with NumPy/SciPy/Statsmodels where applicable).
5. Error handling.
6. At least one executable example.

## Quality gates

- `make check` runs lint (`ruff`) plus the full test suite (`pytest`).
- Coverage targets: engines ≥ 85%, overall ≥ 70% by Day 30.
- The import guard and security suites are **blocking** and never cut.

## Tooling

- `pytest` + `pytest-django`; configuration in `pyproject.toml`.
- `coverage` for coverage reporting.
- `ruff` for lint and formatting.

## Running

```bash
make lint     # ruff check + format check
make test     # pytest (skips gracefully before the Django project exists)
make check    # lint + test
```
