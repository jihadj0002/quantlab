# QuantLab

Modular quantitative research, mathematical computing and financial intelligence platform.

QuantLab is built as a general-purpose computational platform with financial analysis as its
first application domain. Reusable mathematical engines (statistics, probability, linear algebra,
time series, optimization, simulation) sit beneath the Django application and never depend on
Django, the database, or any specific asset.

## Stack

| Layer | Technology |
|---|---|
| Language | Python 3.14 |
| Framework | Django 6.1 (latest stable) |
| Database | Sqlite (local, timezone-aware, UTC) |
| Frontend | Django templates + Plotly (React later) |
| Computation | NumPy, Pandas, SciPy, Statsmodels (added by phase) |
| Jobs | `JobService` contract, synchronous first; Celery later |

## Quick start

```bash
make install          # create venv + install dev dependencies
cp .env.example .env  # local settings (git-ignored)
make doctor           # environment diagnostics
make check            # lint + tests
make run              # start the dev server at http://127.0.0.1:8000/
```

## Layout

```
config/      Django settings, URLs, WSGI/ASGI
apps/        Django applications (core, datasets, experiments, ...)
engines/     Independent computational engines (no Django imports)
domains/     Application domains (finance first)
integrations/ Provider adapters (market data, news, economic data)
templates/   Server-rendered templates and components
static/      CSS, JS, images, vendor assets
local_data/  Parquet datasets, experiment artifacts, models, reports, backups
tests/       Unit, integration, security and architecture tests
scripts/     doctor, seed, backup, tooling
docs/        Requirements, architecture, roadmap, build log, progress
```

## Documentation

- `srs.md` — software requirements and architecture (authoritative requirements).
- `IMPLEMENTATION_PLAN.md` — the 30-day execution plan and daily protocol.
- `future_plan.md` — product vision.
- `docs/` — living architecture docs; `docs/PROGRESS.md` tracks build status.

## Guiding rule

The mathematics layer must never know it is being used for trading. Engines accept generic
numerical data and return structured results; the finance domain is only a consumer.
