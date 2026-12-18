# QuantLab — 30-Day Implementation Plan

**Document type:** Build plan + architecture (frontend, backend, engines, data, testing)
**Status:** Approved scope, ready to execute
**Prepared:** 2026-12-16
**Source of truth:** `srs.md` (requirements and architecture), with `future_plan.md` as product vision
**Target release:** QuantLab v0.1.0 — local quantitative research MVP, complete on Day 30

This document is the single execution reference. It defines the architecture, the file and module layout, the frontend and backend structure, the day-by-day task list, the verification step for every day, the test gates, and the acceptance criteria. It contains no implementation code; it specifies what to build, where it lives, and how each increment is proven.

---

## Table of contents

1. Purpose and codebase assessment
2. Scope, fixed decisions, and definition of "complete"
3. System architecture
4. Repository and module structure
5. Backend architecture
6. Frontend architecture
7. Data, storage, and database architecture
8. Engine architecture
9. Experiment, job, and visualization architecture
10. Integration architecture
11. Finance domain architecture
12. Security, observability, and testing architecture
13. Environment, tooling, and dependencies by phase
14. Daily operating protocol
15. Phase gates and milestone map
16. The 30-day plan (Day 1 – Day 30)
17. Acceptance criteria coverage
18. Deferred backlog (v0.2+)
19. Risk register and cut order
20. Progress, reporting, and release

---

## 1. Purpose and codebase assessment

### 1.1 Current state

As of plan start, `/home/jihad/code/quantlab` contains only:

- `future_plan.md` — concept and product narrative.
- `srs.md` — controlling specification (Django, Sqlite, Django templates, independent engines, finance as a consumer domain).
- `docs/` and `docs/progress/` — created to hold planning and daily evidence.

There is no git repository, no Python environment, no Django project, no database configuration, and no code. The build is greenfield.

### 1.2 Consequences

- Day 1 must establish version control, documentation, environment, and the directory skeleton before any application code.
- The SRS is authoritative wherever it conflicts with the concept document. In particular: general-purpose engines come before finance; Django templates come before React; Sqlite is used from the beginning.
- Every increment is validated by a browser-visible page plus tests. No day ends with a half-wired backend.

### 1.3 How this plan is used

Each day has: a goal, a backend slice, a frontend slice, key files, a viewable verification step, automated checks, and a completion tag. The daily protocol in Section 14 is mandatory. Phase gates in Section 15 must be demonstrated before the next phase begins.

---

## 2. Scope, fixed decisions, and definition of "complete"

### 2.1 Fixed decisions

| Area | Decision |
|---|---|
| Language | Python 3.12 |
| Framework | Django 5.2 LTS |
| Database | Sqlite (local), timezone-aware, UTC internally |
| Initial frontend | Django templates, shared component library, minimal vanilla JS, Plotly |
| Future frontend | React + TypeScript against DRF (not in this 30-day window) |
| Computation | NumPy, Pandas, SciPy, Statsmodels, `arch` for GARCH |
| Visualization | Plotly (server-built figures), PNG export |
| Jobs | `JobService` interface with a synchronous executor; Celery-compatible contract for later |
| API | Django REST Framework added on Day 30, wrapping existing services |
| Engines | Standalone Python packages with no Django imports |
| Domain | `domains/finance` is the only domain, Django-enabled only at its edges |
| Deployment | Local-first; no cloud requirement |
| Secrets | Environment variables only; never committed |

### 2.2 Day-30 definition of complete

QuantLab v0.1.0 is complete when:

1. All 17 SRS MVP acceptance criteria are demonstrably true.
2. All P0 and P1 components from SRS §19.1 are built and tested.
3. The research flow works end to end: dataset import → statistical/engine analysis → reproducible experiment → visualization → financial data → feature engineering → cross-asset/risk → forecast → scenario simulation → forecast evaluation → thin backtest/decision support.
4. Engines are independently testable and provably free of Django and asset-specific logic.
5. A DRF API exposes the same services, and the full stack runs locally from a clean checkout.
6. The build log, progress page, screenshots, and acceptance checklist are current.

### 2.3 Explicitly out of scope for the 30 days

| Deferred capability | Reason |
|---|---|
| News, sentiment, NLP, event studies | SRS "later integrations"; requires provider decisions |
| Fundamentals and macro feeds | Not required for MVP acceptance |
| Portfolio optimization and portfolio positions UI | Phase 8 / P2–P3 |
| Market regime detection, model ensembles | Phase 8 stretch; not needed for MVP |
| Automated research / hyperparameter optimization | Advanced; needs stable model registry first |
| Machine learning boosters, deep learning | SRS marks ML P2, deep learning "later" |
| React migration | P3 |
| Paper trading, broker APIs, live execution | P4 and legally/operationally sensitive |
| Multi-domain expansion (business, science, engineering) | Architecture supports it; not built now |

These items are catalogued in Section 18 so the architecture does not block them.

---

## 3. System architecture

### 3.1 Architectural layers

The system has seven logical layers, all running inside one local Django project:

| Layer | Contents | Rule |
|---|---|---|
| Presentation | Django templates, components, static assets, Plotly output | No mathematical business logic |
| Application | Services that orchestrate use cases (datasets, experiments, forecasts, jobs) | Views never compute; services never render |
| Domain and computational | `engines/` packages: mathematics, statistics, probability, linear algebra, time series, optimization, simulation, machine learning | No Django, no asset knowledge, generic numeric input |
| Domain application | `domains/finance/` services: assets, market data, features, forecasting, risk, backtesting, decision support | Uses engines; owns finance rules |
| Data and integration | Provider adapters, importers, normalizers, dataset service | Provider quirks stay in adapters |
| Persistence | Sqlite metadata + Parquet/NumPy artifacts + report files | No huge arrays in relational JSON |
| Infrastructure | Settings, env, logging, jobs, security, testing, backups | Cross-cutting |

### 3.2 Request lifecycle

Every user action follows the same pattern:

1. Template submits a form or fetch/HTMX request.
2. Django view validates the HTTP request and permissions only.
3. Application service coordinates the use case.
4. Dataset service loads a generic frame; engines compute; domain logic interprets.
5. Result service persists metadata/artifacts and returns a structured result.
6. View renders a template (or chart JSON), never performing the calculation.

### 3.3 Engine dependency direction

```
Template / View / API
        |
        v
Application service (apps/... or domains/finance/services)
        |
        v
Engine (engines/...)  <-- no Django, no assets, generic arrays/frames
        |
        v
NumPy / SciPy / Pandas / Statsmodels
```

An import guard test enforces that `engines/` never imports `django`, `apps`, or `domains`.

### 3.4 Runtime topology

```
Browser (127.0.0.1:8000)
   |
Django dev server: templates, views, services, engines, domain
   |
   +-- Sqlite: users, workspaces, datasets, experiments, finance metadata
   +-- local_data/: Parquet datasets, feature sets, experiment artifacts, models, reports
   +-- media/: uploaded originals
   +-- External APIs (optional): CoinGecko and future providers
   +-- Background worker (later): Celery/Redis behind the JobService contract
```

---

## 4. Repository and module structure

### 4.1 Target directory layout

```
quantlab/
├── manage.py
├── pyproject.toml
├── Makefile
├── .env.example
├── .gitignore
├── .editorconfig
├── README.md
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   └── future.txt
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── local.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── core/
│   ├── accounts/
│   ├── workspace/
│   ├── datasets/
│   ├── data_sources/
│   ├── experiments/
│   ├── visualization/
│   ├── reports/
│   └── audit/
├── engines/
│   ├── base.py
│   ├── registry.py
│   ├── mathematics/
│   ├── statistics/
│   ├── probability/
│   ├── linear_algebra/
│   ├── time_series/
│   ├── optimization/
│   ├── simulation/
│   └── machine_learning/
├── domains/
│   └── finance/
│       ├── apps.py
│       ├── models/
│       ├── services/
│       ├── views/
│       └── urls.py
├── integrations/
│   ├── market_data/
│   ├── news/
│   └── economic_data/
├── templates/
│   ├── base/
│   ├── components/
│   ├── accounts/
│   ├── workspace/
│   ├── dashboard/
│   ├── datasets/
│   ├── mathematics/
│   ├── statistics/
│   ├── probability/
│   ├── linear_algebra/
│   ├── time_series/
│   ├── experiments/
│   ├── visualization/
│   ├── finance/
│   ├── reports/
│   └── errors/
├── static/
│   ├── css/
│   ├── js/
│   ├── images/
│   └── vendor/
├── media/
│   ├── imports/
│   └── exports/
├── local_data/
│   ├── datasets/
│   ├── experiments/
│   ├── models/
│   ├── reports/
│   └── backups/
├── tests/
│   ├── engines/
│   ├── apps/
│   ├── domains/
│   ├── integration/
│   ├── security/
│   └── fixtures/
├── scripts/
│   ├── doctor.py
│   ├── seed_demo.py
│   ├── sync_engine_registry.py
│   └── backup.sh
└── docs/
    ├── ... (SRS §23 files)
    ├── BUILD_LOG.md
    ├── PROGRESS.md
    └── progress/
        └── day-01.png ... day-30.png
```

### 4.2 Boundaries

- `apps/` may import `engines/`, `domains/`, and `integrations/`.
- `domains/finance/` may import `engines/` and `integrations/`; it may use Django models at its own boundary but must not place finance rules inside engines.
- `integrations/` must not import `domains/` or `apps/`; adapters return normalized plain data.
- `engines/` must not import Django, apps, domains, or integrations.
- `templates/` must not contain calculations; only presentation and view-model rendering.

---

## 5. Backend architecture

### 5.1 Django applications and responsibilities

| App | Owns | Must not own |
|---|---|---|
| `core` | health, landing, base views, progress page, shared mixins, settings page | datasets, math |
| `accounts` | custom user, authentication, profile, registration | workspace data rules |
| `workspace` | workspaces, membership, active workspace | datasets |
| `datasets` | dataset records, versions, columns, imports, schema, artifacts, `DatasetService` | statistical algorithms |
| `data_sources` | data source registry and manual sources | provider HTTP details (those live in `integrations/`) |
| `experiments` | experiment config, runs, inputs, results, comparison, reproducibility | mathematical algorithms |
| `visualization` | chart configurations, saved visualizations, Plotly builders | data loading |
| `reports` | exportable report metadata, file references | calculations |
| `audit` | audit log, middleware/recorder | domain logic |

`domains/finance` is a Django-enabled package for finance models/migrations, but all computation is delegated to engines.

### 5.2 Service layer conventions

Every use case is a service, not a fat view:

- Dataset services: registration, import, validation, normalization, preview, versioning.
- Engine services: run an engine operation against a generic frame and return a standard result.
- Experiment services: create draft, validate config, execute, persist, compare, reproduce.
- Job services: enqueue, run, poll, cancel.
- Finance services: asset registry, ingestion, feature computation, cross-asset alignment, risk, forecasting, simulation, evaluation, backtest, decision classification.

A service accepts IDs and primitives, returns structured dictionaries or result objects, and raises typed errors that views translate into user-facing messages.

### 5.3 Data models by phase

| Phase | Models introduced |
|---|---|
| Foundation (Days 4–5) | User, Workspace, WorkspaceMembership, AuditLog |
| Dataset (Days 6–8) | DataSource, DataImport, Dataset, DatasetVersion, DatasetColumn |
| Experiments (Days 16–18) | Experiment, ExperimentRun, ExperimentInput, ExperimentResult, EngineRegistry |
| Visualization (Days 19–21) | ChartConfig, SavedVisualization, Report |
| Finance core (Days 22–24) | AssetType, Asset, Exchange, InstrumentListing, MarketObservation, FeatureDefinition, FeatureDataset |
| Prediction (Days 26–28) | Forecast, ForecastResult, ForecastEvaluation, Scenario, ScenarioResult |
| Backtest (Day 29) | Strategy, Backtest, BacktestTrade, TradeCandidate |
| Deferred schema only | FundamentalObservation, MarketEvent, NewsArticle, Portfolio, PortfolioPosition (created only if needed); otherwise documented for v0.2 |

### 5.4 URL and API map

**Pages (initial):**

| Path | View |
|---|---|
| `/` | landing or redirect to dashboard |
| `/health/` | JSON health |
| `/progress/` | build progress and milestone checklist |
| `/accounts/login/`, `/register/`, `/logout/`, `/password-change/`, `/profile/` | auth |
| `/workspaces/`, `/workspaces/<id>/` | workspace management |
| `/datasets/`, `/datasets/new/`, `/datasets/<id>/`, `/datasets/<id>/versions/`, `/datasets/<id>/preview/`, `/datasets/<id>/upload/` | dataset system |
| `/lab/mathematics/`, `/lab/statistics/`, `/lab/probability/`, `/lab/linear-algebra/`, `/lab/time-series/`, `/lab/optimization/` | engine labs |
| `/engines/` | engine catalog |
| `/experiments/`, `/experiments/new/`, `/experiments/<id>/`, `/experiments/<id>/compare/` | experiments |
| `/visualizations/`, `/visualizations/<id>/` | gallery |
| `/finance/assets/`, `/finance/assets/<id>/`, `/finance/assets/<id>/fetch/` | market explorer |
| `/finance/features/`, `/finance/features/<id>/` | feature studio |
| `/finance/correlation/` | correlation explorer |
| `/finance/risk/` | risk center |
| `/finance/forecasts/`, `/finance/forecasts/new/`, `/finance/forecasts/<id>/` | forecast center |
| `/finance/scenarios/`, `/finance/scenarios/<id>/` | scenario simulator |
| `/finance/backtests/`, `/finance/backtests/new/`, `/finance/backtests/<id>/` | backtesting |
| `/finance/opportunities/` | opportunity scanner |
| `/reports/` | reports |
| `/settings/` | settings |
| `/jobs/<id>/` | job status/polling |

**API (Day 30), all invoking the same services:**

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

### 5.5 Error model

Typed service errors with stable codes: validation, not found, permission, engine failure, data quality, job timeout, provider failure, insufficient data. Views render friendly messages; API returns structured errors. Internal exception details are logged, never shown raw in the UI.

---

## 6. Frontend architecture

### 6.1 Technology and principles

- Server-rendered Django templates with a shared component library.
- Minimal vanilla JavaScript for uploads, job polling, and chart ergonomics.
- Plotly figures built on the server from structured results, embedded as JSON and rendered client-side.
- No calculation logic in templates or JavaScript.
- Consistent visual language via design tokens.

### 6.2 Template hierarchy

```
templates/
├── base/
│   ├── base.html              (document shell, static includes)
│   ├── layout.html            (sidebar + topbar + content block)
│   └── auth_base.html         (centered auth layout)
├── components/
│   ├── sidebar.html
│   ├── topbar.html
│   ├── page_header.html
│   ├── card.html
│   ├── metric_card.html
│   ├── table.html
│   ├── pagination.html
│   ├── form_field.html
│   ├── filter_bar.html
│   ├── alert.html
│   ├── empty_state.html
│   ├── badge.html
│   ├── tabs.html
│   ├── modal.html
│   ├── chart_container.html
│   └── provenance_panel.html   (dataset version, engine version, hash, timestamps)
├── accounts/
├── workspace/
├── dashboard/
├── datasets/
├── mathematics/
├── statistics/
├── probability/
├── linear_algebra/
├── time_series/
├── experiments/
├── visualization/
├── finance/
├── reports/
└── errors/
```

### 6.3 Navigation

Sidebar groups match SRS §18:

- Overview
- Datasets
- Mathematical Laboratory: Mathematics, Statistics, Probability, Linear Algebra, Numerical Methods, Optimization, Time Series
- Experiments
- Visualizations
- Financial Intelligence: Market Explorer, Features, Correlation, Risk, Forecasting, Scenarios, Backtesting, Opportunities, Data Sources
- Reports
- Settings

Every navigation entry must resolve to a real page from Day 3 onward (placeholder pages initially), so no increment ships a dead link.

### 6.4 Interaction states

Every list and form defines: loading, empty, success, validation error, permission error, server error. Long operations use a job status pattern: submit → job id → poll → result. Uploads show progress and per-row validation errors. Charts show an empty state when no result exists.

### 6.5 Charts

- Server-side figure builder returns typed chart configuration JSON.
- Shared `chart_container` component handles sizing, titles, units, time axes, legend, and export.
- Chart types introduced progressively: line, candlestick, volume, histogram, box, density, scatter with regression line, heatmap, forecast interval, fan chart, equity curve, drawdown.
- PNG export via Plotly image export; saved chart configurations are reusable from the gallery.

### 6.6 Frontend-backend contract

Pages and API consume the same service payloads: a structured result envelope containing status, engine/operation/version, inputs, results, metadata, warnings, timings, and provenance. This keeps the future React migration mechanical.

---

## 7. Data, storage, and database architecture

### 7.1 Storage split

| Data | Storage |
|---|---|
| Users, workspaces, settings, audit | Sqlite |
| Dataset metadata, schemas, versions, imports | Sqlite |
| Normalized datasets, feature sets | Parquet under `local_data/datasets/` |
| Experiment inputs/outputs, artifacts | Sqlite metadata + files under `local_data/experiments/` |
| Forecast/scenario/backtest results | Sqlite (summary) + optional artifacts |
| Reports | `local_data/reports/` |
| Uploaded originals | `media/imports/` |
| Backups | `local_data/backups/` |

### 7.2 Dataset lifecycle

1. Acquire (API, CSV, Excel, JSON, manual).
2. Validate (types, timestamps, duplicates, missing policy, size).
3. Normalize (consistent internal representation).
4. Register metadata and source lineage.
5. Persist a versioned Parquet artifact with schema and checksum.
6. Expose through `DatasetService` to any engine or domain.
7. Derive feature datasets with their own versions.

### 7.3 Database rules

- Never add a column per asset; assets are rows and observations are separate time-series rows.
- Version datasets and features; experiments reference exact versions.
- Store timezone-aware timestamps, UTC internally.
- Use decimals where exact monetary decimals matter; use arrays for science.
- Never store large arrays in JSON columns; store file references and checksums.
- Preserve provider, import batch, source timestamp, and data quality flags.
- Enforce uniqueness on observation identity (listing, interval, timestamp).

### 7.4 Reproducibility keys

Every experiment, feature set, forecast, scenario, and backtest stores: dataset id + version + artifact checksum, engine name + version, normalized parameters, code revision, execution timestamp, random seed (where applicable), and a reproducibility hash. Re-running the same inputs must yield the same hash and, for deterministic engines, the same results.

---

## 8. Engine architecture

### 8.1 Shared contract

Every engine operation provides:

- Metadata: name, category, version, description, supported inputs, parameter schema, output schema.
- Validation: checks input types, shapes, missing values, and parameter ranges before compute.
- Execution: accepts generic numerical data (arrays/frames) and parameters; returns a standard result envelope.
- Errors: typed validation and computation errors, never raw exceptions.
- Documented examples and unit tests with known numerical values.

### 8.2 Result envelope

Fields: status, engine, operation, version, inputs, parameters, results, metadata (sample size, missing values, timing), warnings, reproducibility information. Result schemas are versioned so stored experiments remain interpretable.

### 8.3 Engines

| Engine | Scope in this plan | Introduced |
|---|---|---|
| Mathematics | arithmetic, algebra, calculus, numeric differentiation/integration, root finding, optimization basics, safe expression parser | Day 10 |
| Statistics | central tendency, dispersion, position, shape, covariance/correlation, regression | Days 11–12 |
| Probability | distributions, conditional/joint, Bayes, confidence intervals, sampling | Day 13 |
| Linear algebra | matrix/vector ops, inverse, determinant, eigen, SVD, PCA | Day 14 |
| Hypothesis testing | t/z/chi-square | Day 14 |
| Time series | moving averages, EMA, rolling stats, differencing, stationarity, decomposition, AR/ARIMA, GARCH | Day 15 |
| Optimization | gradient descent, golden section, constrained basics | Day 10/15 (registered), extended later |
| Simulation | Monte Carlo, GBM, bootstrap, scenario generation | Day 27 |
| Machine learning | registry and evaluation scaffolding; sklearn baseline optional | Day 26 (optional/stretch) |

### 8.4 Registry and catalog

The code registry is the source of truth. A management command syncs it into the `EngineRegistry` table for display and experiment validation. The `/engines/` page is generated from the registry, proving the UI is decoupled from individual algorithms.

### 8.5 Safe expression parser

Allowlist of operators, constants, and functions; AST-only evaluation; strict rejection of names, imports, attribute access, comprehensions, and dunder access. Security tests are mandatory and run on every change to the parser.

---

## 9. Experiment, job, and visualization architecture

### 9.1 Experiment lifecycle

Draft → Queued → Running → Completed / Failed / Cancelled.

A run stores: experiment reference, dataset version reference, engine/operation/version, normalized parameters, input snapshot/checksum, start/end timestamps, duration, status, result envelope, artifacts, error message, and reproducibility hash.

### 9.2 Comparison and reproduction

Users can compare 2–5 runs side by side (config and numeric differences) and re-run any completed run with identical inputs, producing a new run with the same hash. Export is available as JSON and CSV.

### 9.3 Jobs

`JobService` abstracts execution: initially synchronous with timeouts and guards, later Celery/Redis without changing services. Jobs expose status, progress notes, cancellation, and result references. UI polls `/jobs/<id>/` and renders progress.

### 9.4 Visualization

A visualization service converts result envelopes into chart configurations. `ChartConfig` stores type and options; `SavedVisualization` links a chart to its source result/experiment. The gallery re-renders saved configurations and supports PNG export.

---

## 10. Integration architecture

- One adapter per provider, implementing a capability-declaring interface: test connection, supported assets, supported intervals, fetch historical data, fetch quote, normalize.
- Adapters return normalized plain structures with source metadata; they never write Django models directly.
- Ingestion services validate, deduplicate, upsert observations, and record lineage and quality flags.
- Credentials come from environment variables. Adapters implement retries, timeouts, caching, and rate-limit handling.
- Initial providers: CoinGecko (crypto) and a manual/CSV provider. Additional providers are added without touching finance rules.

---

## 11. Finance domain architecture

### 11.1 Assets

Assets are categorized (crypto, stock, ETF, index, commodity, forex, other). Listings bind assets to exchanges, tickers, and verified listing status. Seed data includes BTC, ETH, NVDA, AAPL, TSLA, SPCX, XAU, and SPX, with listing status stored explicitly rather than assumed.

### 11.2 Market data

OHLCV observations at 1 hour, 1 day, and 1 week are supported initially, with per-listing calendars and timezone-aware timestamps. Ingestion is idempotent.

### 11.3 Features

Feature definitions are versioned and reusable. Built-in features: percentage and log returns, rolling means and volatility, momentum, RSI, moving-average distance, lagged variables, rolling extrema. Custom features use the restricted parser.

### 11.4 Forecasting and scenarios

Finance forecasting orchestration selects a model, trains on a chronological window, produces a point forecast and interval, and stores provenance. Simulation produces scenario distributions and fan-chart data. Evaluation compares stored forecasts to realized outcomes using directional accuracy, MAE, RMSE, MAPE, Brier, log loss, calibration, and interval coverage.

### 11.5 Risk and backtesting

Risk: volatility, maximum drawdown, Sharpe, Sortino, VaR, CVaR, exposure, correlation risk, scenario risk. Backtesting: strategy definition, chronological execution, fees, slippage, position sizing, performance metrics, equity/drawdown series, benchmark comparison, and walk-forward support. Decision support classifies candidates as Strong, Potential, Weak, Rejected, or Insufficient data, with reasons.

---

## 12. Security, observability, and testing architecture

### 12.1 Security

- Django authentication and session security; CSRF on all forms.
- Login-required middleware for application areas; public landing/auth only.
- Upload allowlists, MIME/extension checks, size limits, safe filenames, path confinement.
- Restricted formula execution; no `eval`, imports, or attribute access.
- No secrets in code; `.env` only.
- No untrusted pickle loading; prefer safe artifact formats.
- Server errors logged with correlation IDs; internal details not shown to users.
- Workspace-level isolation on all queries.

### 12.2 Logging and audit

Structured logging for requests, imports, engine runs, experiments, jobs, ingestion, forecasts, backtests, and failures. AuditLog records who did what and when. Job and experiment history are first-class, not log-only.

### 12.3 Test pyramid

| Level | Coverage |
|---|---|
| Unit | Every engine operation against known values; parsers; validators; metric functions |
| Integration | Import → dataset service → engine → result persistence; experiment run; ingestion; forecast → evaluation |
| Application | Auth, permissions, uploads, experiment creation, chart generation, exports, error handling |
| Financial correctness | Chronological splits, no lookahead, missing observations, calendars, transaction costs, calibration, execution assumptions |
| Security | Parser rejection, upload attacks, path traversal, permission bypass, secret absence |
| Architecture | Import guard proving engines do not depend on Django/apps/domains |

Minimum quality bar for any engine operation: documented input/output, validation, numerical correctness tests, error handling, and an executable example.

### 12.4 Quality gates

`make check` runs lint plus the full test suite. Coverage targets: engines ≥ 85%, overall ≥ 70% by Day 30. Import guard and security suites are blocking.

---

## 13. Environment, tooling, and dependencies by phase

### 13.1 Tooling

`Makefile` targets: `install`, `db`, `migrate`, `seed`, `run`, `test`, `lint`, `check`, `demo`, `backup`, `doctor`. `pyproject.toml` centralizes lint, test, and coverage configuration. `scripts/doctor.py` reports Python, Sqlite, Redis, and tool versions.

### 13.2 Dependency introduction

| Phase | Packages |
|---|---|
| Day 1 | Django, psycopg[binary], django-environ, pytest, pytest-django, coverage, ruff |
| Day 7 | openpyxl, pyarrow |
| Days 10–15 | numpy, pandas, scipy, statsmodels, arch |
| Days 19–21 | plotly, kaleido (export) |
| Day 23 | requests or httpx |
| Day 26 | scikit-learn (baseline models; optional) |
| Day 30 | djangorestframework, optional drf-spectacular |
| `future.txt` (not installed now) | celery, redis, torch, xgboost, lightgbm, pymc, optuna, vectorbt |

### 13.3 Environment files

`.env.example` documents: secret key, debug flag, allowed hosts, database URL, data directory roots, upload size limit, provider API keys, job timeout, and chart export settings. Real values stay in `.env`, which is ignored by git.

---

## 14. Daily operating protocol

Every day, without exception:

1. Create branch `day-NN-<slug>`.
2. Implement the backend slice: models, migration, service, tests.
3. Implement the frontend slice: template, route, wiring to the service.
4. Run `make check` and fix all failures.
5. Start the server and open the day's verification URL.
6. Save a screenshot to `docs/progress/day-NN.png`.
7. Append the day's entry to `docs/BUILD_LOG.md` (built, verified, known gaps).
8. Update the in-app `/progress/` milestone data.
9. Commit and tag `day-NN`.
10. Do not begin the next day with a failing server, failed tests, or an uncommitted migration.

Definition of a "viewable update": a stable URL that renders the new capability, a screenshot, and a build-log entry. Days with no page (only Day 1) use terminal tooling output (`make doctor`) as the evidence instead.

---

## 15. Phase gates and milestone map

| Gate | Day | Theme | Demonstrable result |
|---|---|---|---|
| G1 | 4 | Foundation | Register, log in, authenticated dashboard |
| G2 | 8 | Datasets | Upload, validate, preview, version |
| G3 | 15 | Engines | All core engines usable in the labs |
| G4 | 18 | Experiments | Reproducible runs, history, comparison |
| G5 | 21 | Visualization | Charts generated, saved, reopened |
| G6 | 25 | Finance | Real data, features, cross-asset, risk |
| G7 | 28 | Prediction | Forecast, scenarios, evaluation |
| G8 | 30 | Release | API, full demo, acceptance checklist, v0.1.0 |

| Days | Phase |
|---|---|
| 1–4 | Foundation |
| 5–8 | Platform data layer |
| 9–15 | Independent engines |
| 16–18 | Experiment system |
| 19–21 | Jobs and visualization |
| 22–25 | Finance domain |
| 26–29 | Prediction, simulation, evaluation, backtest |
| 30 | API, hardening, release |

---

## 16. The 30-day plan

### Day 1 — Repository, documentation, environment

**Goal:** establish a reproducible workspace and the documentation contract before any application code.

**Backend slice**
- Initialize git, ignore rules, editor configuration, environment template, README.
- Create requirements split (base, development, future) with pinned versions.
- Create lint/test/coverage configuration and Make targets.
- Create `scripts/doctor.py` (environment diagnostics) and the empty project skeleton.
- Write all SRS §23 documentation files plus `docs/BUILD_LOG.md` and `docs/PROGRESS.md`.

**Frontend slice**
- None yet; the deliverable is terminal-verifiable.

**Key files:** `README.md`, `.gitignore`, `.env.example`, `Makefile`, `pyproject.toml`, `requirements/*`, `scripts/doctor.py`, `docs/*`.

**Viewable verification:** `make doctor` prints a status table for Python, Sqlite, Redis, and Git; the repository tree matches Section 4; documentation files exist.

**Automated checks:** `make lint` passes on tooling files.

**Done when:** clean install succeeds, docs exist, skeleton committed. Tag `day-01`.

---

### Day 2 — Django project, Sqlite, health check

**Goal:** a running local application with verified database connectivity.

**Backend slice**
- Split settings into base/development/local, environment-driven.
- Configure Sqlite, logging, static and media roots, local data roots.
- Create `apps/core` with landing and JSON health endpoints.
- Create URL configuration, WSGI/ASGI entry points.

**Frontend slice**
- Minimal base document shell and landing page showing QuantLab identity.

**Routes:** `/`, `/health/`.

**Viewable verification:** migrate succeeds; `/` renders; `/health/` reports application and database status.

**Automated checks:** health success test; health failure path test; settings smoke test.

**Done when:** server starts from a clean environment and health is green. Tag `day-02`.

---

### Day 3 — Design system, layout, navigation, progress page

**Goal:** a coherent application shell with no dead navigation and a visible build-progress surface.

**Backend slice**
- Placeholder views for every navigation destination.
- Error handlers and templates (404, 500).
- Progress page that reads the milestone/build-log data.

**Frontend slice**
- Design tokens and application CSS.
- Base layout with sidebar, topbar, content region.
- Reusable components: page header, card, metric card, table, pagination, form field, filter bar, alert, empty state, badge, tabs, modal, provenance panel.
- Navigation grouped per SRS §18.
- Responsive behavior and accessible focus states.

**Routes:** all sidebar destinations plus `/progress/`.

**Viewable verification:** every sidebar entry opens a real page; the progress page lists completed milestones and links to screenshots.

**Automated checks:** route smoke tests for all navigation entries; template render tests.

**Done when:** no 404s from navigation and the shell is consistent. Tag `day-03`.

---

### Day 4 — Accounts and authentication

**Goal:** a secure entry point; the first full backend-plus-frontend vertical slice.

**Backend slice**
- Custom user model and accounts app configuration.
- Registration, login, logout, password change.
- Auto-create default workspace on registration.
- Login-required protection for application routes; public landing, login, register only.
- Profile service and basic preferences.

**Frontend slice**
- Auth layout, login, registration, password-change, and profile templates.
- Authenticated dashboard shell after login.
- Inline validation and clear error messaging.

**Viewable verification:** register → automatic login → dashboard; logout redirects; protected route redirects when anonymous; wrong credentials show an error; CSRF enforced.

**Automated checks:** registration, login, logout, redirect, password change, duplicate username/email.

**Done when:** the full auth loop is usable and tested. Tag `day-04` — **Gate G1**.

---

### Day 5 — Workspace, audit, admin, settings

**Goal:** multi-workspace scoping and an auditable record of user actions.

**Backend slice**
- Workspace and membership models, active-workspace session handling.
- AuditLog recorder and middleware/decorator.
- Admin registration for core entities.
- Settings page service.

**Frontend slice**
- Workspace list, create, edit, switch.
- Audit log table with filters and pagination.
- Settings page shell.

**Viewable verification:** create a second workspace, switch between them, and see workspace-scoped audit entries.

**Automated checks:** workspace isolation, audit entry creation, admin access control.

**Done when:** workspace switching and audit visibility work. Tag `day-05`.

---

### Day 6 — Dataset models and registry UI

**Goal:** the asset-agnostic dataset catalogue.

**Backend slice**
- Models: Dataset, DatasetVersion, DatasetColumn, DataSource, DataImport.
- Constraints and indexes; migrations; admin.
- Dataset query service with permissions and workspace scoping.

**Frontend slice**
- Dataset list with search, filters, pagination.
- Create/edit dataset forms.
- Dataset detail page with version and schema sections.

**Viewable verification:** create a dataset, find it in the list, open its detail page.

**Automated checks:** model validation, slug uniqueness, permission checks, list filters.

**Done when:** catalogue management is complete. Tag `day-06`.

---

### Day 7 — CSV, Excel, and JSON import with validation

**Goal:** trustworthy ingestion with visible validation feedback.

**Backend slice**
- Upload service and format-specific parsers.
- Validation: header detection, dtype inference, duplicate headers, empty rows, size limits, encoding issues.
- Row-level error reporting.
- Artifact storage for original uploads and import lifecycle status.
- Security: allowlisted extensions and MIME types, filename sanitization, size cap, path confinement.

**Frontend slice**
- Upload page with progress, accepted formats, and a validation report table.
- Import history on dataset detail.

**Viewable verification:** upload a good CSV and see the row count; upload a broken CSV and see exact failing rows; oversized file is rejected with a clear message.

**Automated checks:** parser and validator unit tests; malicious filename and path-traversal tests.

**Done when:** imports are safe and errors are actionable. Tag `day-07`.

---

### Day 8 — Normalization, Parquet, preview, versioning, DatasetService

**Goal:** turn imports into versioned analysis-ready artifacts and the shared data interface.

**Backend slice**
- Normalize to Parquet with schema metadata and checksum.
- Populate DatasetColumn metadata (type, unit, timezone, missing policy).
- Dataset service: get dataset, get version, get schema, get frame for selected columns.
- Version bump and regenerate flow.

**Frontend slice**
- Preview page: first rows, dtypes, null counts, min/max.
- Column metadata editor.
- Version history.

**Viewable verification:** preview an uploaded dataset; re-upload to create v2 while v1 remains accessible.

**Automated checks:** import → service → frame integration test; version immutability; schema inference.

**Done when:** the dataset service is the only way engines receive data. Tag `day-08` — **Gate G2**.

---

### Day 9 — Engine framework and catalog

**Goal:** a uniform, decoupled computation contract.

**Backend slice**
- Engine interface: validate, execute, metadata; standard result envelope; typed errors.
- Registry with metadata, versions, parameter schemas, output schemas.
- Result schema versioning.
- Engine registry sync command into the database.
- Import-guard test proving engines do not depend on Django/apps/domains.

**Frontend slice**
- Engine catalog page generated from the registry: name, category, version, inputs, parameters.

**Viewable verification:** the catalog lists registered engines and their metadata from code, not hardcoded templates.

**Automated checks:** registry contract, result serialization, import guard, version enforcement.

**Done when:** the framework and guard are in place. Tag `day-09`.

---

### Day 10 — Mathematics engine and safe expression parser

**Goal:** the first real computation surface, with a hardened parser.

**Backend slice**
- Arithmetic, algebra, calculus (numeric derivatives and integrals), numerical root finding, basic optimization (gradient descent, golden section).
- Basic matrix/vector operations: creation, multiplication, transpose, inverse, determinant.
- Restricted expression parser: allowlisted functions and operators, AST-only evaluation, rejection of imports, names, attributes, dunder access.
- Operation schemas for UI form generation.

**Frontend slice**
- Math Lab: operation picker, parameter form (including basic matrix inputs), result card, formatted output, error display.

**Viewable verification:** mean of `[2,-1,3,-2,3]` equals 1; integral of x² over [0,1] matches the analytic value; the parser rejects `__import__` and dunder access.

**Automated checks:** golden values; parser security suite; empty/invalid input handling.

**Done when:** math lab is usable and the parser is proven safe. Tag `day-10`.

---

### Day 11 — Statistics: descriptive, dispersion, position, shape

**Goal:** complete descriptive statistics over any dataset column.

**Backend slice**
- Mean, median, mode, variance, standard deviation, min/max/range, quartiles, deciles, percentiles, skewness, kurtosis.
- Missing-value policy and sample-size metadata.
- Standard result envelope with warnings for low sample sizes.

**Frontend slice**
- Statistics page: dataset/column selector, metric table, sample and missing-value summary, interpretation notes.

**Viewable verification:** run metrics against an uploaded dataset and see all values; compare against a known fixture.

**Automated checks:** parity with NumPy/SciPy; constant and empty input errors; missing-value handling.

**Done when:** descriptive statistics are trusted and visible. Tag `day-11`.

---

### Day 12 — Statistics: relationships and regression

**Goal:** correlation and regression analysis with transparent outputs.

**Backend slice**
- Covariance, Pearson, Spearman, Kendall tau and partial correlation.
- Linear, multiple, and polynomial regression; coefficients, intercept, R², residuals, standard errors.
- Multiple regression diagnostics: design matrix with multiple predictors, adjusted R², F-test, coefficient SE/t/p/CI, VIF/collinearity, Durbin–Watson, Breusch–Pagan, residual normality and categorical encoding.
- Optional robust standard errors and logistic regression for binary targets.
- Insufficient-data and collinearity warnings.

**Frontend slice**
- Correlation page for two columns (with method selection).
- Regression page: multi-X/Y selection, degree, coefficient table, diagnostics summary, residual summary, interpretation notes.

**Viewable verification:** a perfect-line fixture yields exact slope/intercept and R² equal to 1; a multi-predictor fixture shows coefficients, VIF and residual diagnostics.

**Automated checks:** parity with Statsmodels; edge cases (constant X, too few rows); multi-X diagnostics.

**Done when:** correlation and regression are usable. Tag `day-12`.

---

### Day 13 — Probability, random variables and distributions

**Goal:** probability and uncertainty calculations as a first-class lab, built around random variables.

**Backend slice**
- Random-variable toolkit: PMF/PDF, CDF, expectation, variance, transformations, joint and conditional variables, law of total probability.
- Discrete distributions: Bernoulli, binomial, geometric, negative binomial, hypergeometric, Poisson, discrete uniform.
- Continuous distributions: uniform, normal, lognormal, exponential, gamma, beta, chi-square, Student t, F, Weibull.
- Distribution operations: PDF/PMF, CDF, quantile, tail probability, mean/variance.
- Conditional and joint probability; Bayes update.
- Confidence intervals; sampling and resampling.
- Parameter validation.

**Frontend slice**
- Probability calculator: random variable/distribution picker, parameters, value, mode, threshold probability; result explanation with moments.

**Viewable verification:** standard-normal CDF at 0 equals 0.5; a Bernoulli expectation/variance example matches theory; a non-normal CDF (e.g. gamma) computes; a Bayes example updates prior to posterior.

**Automated checks:** parity with SciPy across the distribution catalog; invalid parameters; numerical stability; RV moment checks.

**Done when:** probability calculations are visible and tested. Tag `day-13`.

---

### Day 14 — Linear algebra, sampling and hypothesis testing

**Goal:** matrix computation, sampling foundations and statistical inference.

**Backend slice**
- Advanced matrix/vector operations: rank, eigenvalues/eigenvectors, SVD, PCA, covariance matrices.
- Sampling methods: simple random, stratified, systematic, cluster, bootstrap, permutation.
- Sampling distributions: standard error, central limit theorem demonstration, resampling summaries.
- Hypothesis tests: one/two-sample and paired t-test, z-test, chi-square goodness-of-fit and independence, ANOVA, Mann–Whitney, Wilcoxon, Kruskal–Wallis, proportion, variance/F and normality tests.
- Effect sizes, multiple-comparison correction and p-value interpretation.
- Dimension, singularity and sample-size validation.

**Frontend slice**
- Matrix calculator with editable grid.
- Sampling page with method, sample size and distribution summary.
- Hypothesis-test page with dataset/column inputs, test picker, effect size and p-value interpretation.

**Viewable verification:** known matrix inverse; PCA explained variance on a sample; bootstrap standard error matches theory on a synthetic fixture; t-test and ANOVA results show p-values and decisions.

**Automated checks:** parity with NumPy/SciPy/Statsmodels; singular-matrix and mismatched-dimension errors; sampling reproducibility; test edge cases.

**Done when:** linear algebra and inference are usable in the UI. Tag `day-14`.

---

### Day 15 — Time-series engine

**Goal:** the sequential-data foundation required for forecasting.

**Backend slice**
- Moving average, exponential smoothing, rolling statistics, differencing.
- ACF/PACF and Ljung–Box diagnostics; train/test splitting.
- Stationarity testing (ADF), decomposition.
- AR/ARIMA/SARIMA and VAR; GARCH via `arch` with a documented fallback if unavailable; Kalman scaffold.
- Forecast horizon and frequency validation.

**Frontend slice**
- Time-Series Lab: dataset/column, method, parameters, output table, stationarity result, forecast values.

**Viewable verification:** moving average matches Pandas; ARIMA forecast on a synthetic AR(1) series; ADF p-value displayed.

**Automated checks:** deterministic synthetic-series tests; leakage and horizon guards.

**Done when:** the time-series engine is ready for finance forecasting. Tag `day-15` — **Gate G3**.

---

### Day 16 — Experiment models and creation UI

**Goal:** reproducible research objects rather than ad hoc calculations.

**Backend slice**
- Models: Experiment, ExperimentRun, ExperimentInput, ExperimentResult, EngineRegistry; statuses.
- Validation: dataset version exists, engine/operation registered, parameters valid.
- Draft creation service.

**Frontend slice**
- Create-experiment wizard: name, dataset version, engine/operation, parameter form derived from schema.
- Draft list with status badges.

**Viewable verification:** save a draft; reject an invalid engine or dataset version with a clear message; detail page shows the config.

**Automated checks:** validation, version pinning, permission scoping.

**Done when:** experiments can be defined safely. Tag `day-16`.

---

### Day 17 — Execution pipeline and result pages

**Goal:** run an experiment and persist everything needed to reproduce it.

**Backend slice**
- Execution service: validate → load frame → engine execute → persist result, duration, versions, reproducibility hash.
- Artifacts: inputs, outputs, metadata per run.
- Status transitions and friendly failure capture.

**Frontend slice**
- Run action with confirmation.
- Result page: metric cards/tables plus a provenance panel (dataset version, engine version, hash, timestamps).

**Viewable verification:** a descriptive-statistics experiment runs end to end; a forced failure ends in Failed without corrupting data.

**Automated checks:** integration run, failure path, artifact creation, hash stability.

**Done when:** results are stored and reproducible. Tag `day-17`.

---

### Day 18 — History, detail, re-run, compare, export

**Goal:** a usable research record.

**Backend slice**
- History filters (engine, dataset, status, date) and pagination.
- Re-run from stored config.
- Comparison service for 2–5 runs.
- JSON/CSV export of results.

**Frontend slice**
- Experiment history table.
- Detail page.
- Side-by-side comparison view with numeric diffs.
- Export buttons.

**Viewable verification:** the same configuration run twice yields identical hashes and outputs; comparison highlights differences; exports download.

**Automated checks:** hash stability, comparison edge cases, export content.

**Done when:** experiment history and comparison work. Tag `day-18` — **Gate G4**.

---

### Day 19 — Execution controls and chart foundation

**Goal:** non-blocking execution semantics and the first visualization pipeline.

**Backend slice**
- JobService interface with synchronous executor, timeouts, cancellation, progress notes.
- Job status endpoint for polling.
- Visualization model for chart configuration.
- Server-side Plotly figure builder and chart JSON contract.

**Frontend slice**
- Job status page with polling and cancel.
- First dataset line chart embedded via the shared chart container.

**Viewable verification:** a long computation shows Queued → Running → Completed without blocking the page; cancel works; the line chart renders.

**Automated checks:** job state machine, cancellation, figure JSON snapshot.

**Done when:** jobs and charts have stable contracts. Tag `day-19`.

---

### Day 20 — Statistical and relationship charts

**Goal:** every analysis type gets an appropriate visual.

**Backend slice**
- Histogram, box plot, density, scatter with regression line, correlation heatmap, time-series line/area.
- Chart option handling: labels, units, time axes, multiple series.
- PNG export.

**Frontend slice**
- Charts on statistics, regression, correlation, and experiment-result pages.
- Shared export control.

**Viewable verification:** a statistics run shows histogram and box plot; regression shows scatter with line; correlation shows a heatmap; PNG downloads.

**Automated checks:** chart builder tests, serialization, label/unit handling.

**Done when:** charts cover all current analyses. Tag `day-20`.

---

### Day 21 — Visualization gallery and reports scaffold

**Goal:** saved, reusable visual research artifacts.

**Backend slice**
- SavedVisualization CRUD linked to experiments/results.
- Report model scaffold and export action placeholder.

**Frontend slice**
- Gallery grid with filters.
- Reopen and re-render saved charts.
- Delete and permission states.
- "Save to gallery" action from result pages.

**Viewable verification:** save a chart, find it in the gallery, reopen it identically, and delete it.

**Automated checks:** permission scoping, render parity, delete behavior.

**Done when:** the gallery is usable. Tag `day-21` — **Gate G5**.

---

### Day 22 — Finance models, seed data, Market Explorer

**Goal:** introduce the finance domain as a consumer of the platform.

**Backend slice**
- Finance models: AssetType, Asset, Exchange, InstrumentListing.
- Seed command for BTC, ETH, NVDA, AAPL, TSLA, SPCX, XAU, SPX with explicit listing status.
- Archive behavior and validation.

**Frontend slice**
- Market Explorer list with category filters and search.
- Asset detail page skeleton.
- Create, edit, archive forms.

**Viewable verification:** seed produces eight assets; create/edit/archive works; archived assets leave active lists.

**Automated checks:** idempotent seed, listing-status correctness, symbol uniqueness.

**Done when:** assets are managed end to end. Tag `day-22`.

---

### Day 23 — Provider adapters and OHLCV ingestion

**Goal:** real market data in the system, with lineage.

**Backend slice**
- Provider interface and capability declaration.
- CoinGecko adapter and manual/CSV adapter.
- MarketObservation model with unique identity, quality flags, and source lineage.
- Ingestion command with retries, timeouts, rate-limit handling, caching, and idempotent upsert.

**Frontend slice**
- "Fetch data" action on asset detail.
- Last-sync status and error display.
- Candlestick and volume chart.

**Viewable verification:** fetch BTC daily and NVDA daily; candles render; re-running does not duplicate rows; a rate-limit failure is shown gracefully.

**Automated checks:** adapter normalization fixtures, idempotent ingestion, quality flags.

**Done when:** real OHLCV data is visible and trustworthy. Tag `day-23`.

---

### Day 24 — Feature engineering and Feature Studio

**Goal:** transform raw observations into versioned, reusable features.

**Backend slice**
- FeatureDefinition and FeatureDataset models.
- Built-in features: returns, log returns, rolling mean/volatility, momentum, RSI, moving-average distance, rolling extrema, lags.
- Custom features through the restricted parser.
- Versioned feature artifacts and provenance.

**Frontend slice**
- Feature Studio: dataset selection, feature picker/composer, compute, preview table, chart overlay.

**Viewable verification:** generate features for BTC v1; preview the columns; overlay close versus MA20; recompute creates a new version while the old one persists.

**Automated checks:** parity with Pandas; formula safety; version immutability.

**Done when:** features are reusable and versioned. Tag `day-24`.

---

### Day 25 — Cross-asset analysis and risk basics

**Goal:** relationships between assets and first risk metrics.

**Backend slice**
- Aligned return matrix (timezone-aware inner join, no lookahead).
- Correlation matrix, rolling correlation, beta versus benchmark, lead-lag.
- Risk service: volatility, maximum drawdown, Sharpe, Sortino, VaR, CVaR.
- Window and asset-count validation.

**Frontend slice**
- Correlation Explorer with multi-select assets, heatmap, rolling correlation chart.
- Risk Center asset card with window selector.

**Viewable verification:** select BTC, NVDA, and SPX to see a matrix and heatmap; risk metrics update when the window changes.

**Automated checks:** alignment and leakage tests, metric golden values, missing-data handling.

**Done when:** cross-asset and risk views are live. Tag `day-25` — **Gate G6**.

---

### Day 26 — Forecasting

**Goal:** the first end-to-end prediction workflow using existing engines.

**Backend slice**
- Finance forecasting service orchestrating time-series, statistics, and regression engines.
- Models: historical mean, moving average, exponential smoothing, ARIMA, linear/multiple regression.
- Model registry with versions and schemas.
- Forecast and ForecastResult models storing intervals and full provenance.
- Optional stretch: Ridge and RandomForest baselines via scikit-learn.

**Frontend slice**
- Forecast page: asset/dataset, horizon, model, training window; run action.
- Forecast chart with interval.
- Provenance panel.

**Viewable verification:** BTC seven-day ARIMA and regression forecasts are computed, stored, and charted with intervals.

**Automated checks:** horizon validation, no leakage, seeded determinism, provenance completeness.

**Done when:** forecasts can be produced and reopened. Tag `day-26`.

---

### Day 27 — Monte Carlo and scenarios

**Goal:** distributions of possible futures rather than a single number.

**Backend slice**
- Simulation engine: GBM, bootstrap, random processes.
- Scenario and ScenarioResult models.
- Percentile outputs (5/25/50/75/95), probability above target, probability below threshold.
- Path-count guards and automatic job escalation for heavy runs.

**Frontend slice**
- Scenario Simulator: horizon, path count, thresholds.
- Fan chart and percentile table.
- Run status handling.

**Viewable verification:** 10,000 paths finish within the time budget; the fan chart and probabilities are internally consistent; oversized runs queue.

**Automated checks:** seeded reproducibility, percentile correctness, guard behavior.

**Done when:** scenario simulation is usable and bounded. Tag `day-27`.

---

### Day 28 — Forecast evaluation, walk-forward, calibration

**Goal:** prove whether forecasts are trustworthy.

**Backend slice**
- Chronological walk-forward utility.
- Metrics: directional accuracy, MAE, RMSE, MAPE, Brier score, log loss, calibration bins, interval coverage.
- ForecastEvaluation model and evaluate-on-horizon job.
- Retention of original forecasts for honest back-evaluation.

**Frontend slice**
- Forecast Center list with status.
- Evaluation dashboard: accuracy over time, calibration plot, interval coverage.
- Filtering by asset/model/horizon.

**Viewable verification:** an expired forecast automatically evaluates; calibration and accuracy charts populate.

**Automated checks:** metric golden values, leakage guards, evaluation idempotence.

**Done when:** forecasts are evaluated with evidence. Tag `day-28` — **Gate G7**.

---

### Day 29 — Backtesting and decision support (thin slice)

**Goal:** test strategies against history and classify opportunities conservatively.

**Backend slice**
- Strategy model (initial rules: moving-average crossover).
- Backtest runner with chronological execution, fees, slippage, position sizing.
- Metrics: total return, CAGR, win rate, profit factor, Sharpe, Sortino, maximum drawdown, expectancy, Calmar.
- Backtest and BacktestTrade models.
- TradeCandidate with classification: Strong, Potential, Weak, Rejected, Insufficient data, with reasons.

**Frontend slice**
- Strategy Builder.
- Backtest report: equity curve, drawdown, metrics, benchmark comparison.
- Opportunity Scanner list with classification and reasons.

**Viewable verification:** run an MA(20/50) backtest on BTC; see metrics and equity chart; a candidate is generated with a reasoned classification.

**Automated checks:** chronological execution, fee accounting, lookahead prevention, classification rules.

**Done when:** backtest and decision surfaces work. Tag `day-29`.

---

### Day 30 — API, hardening, acceptance, release

**Goal:** close the loop with a stable API, security review, and a verified release.

**Backend slice**
- DRF setup and routers under `/api/v1/` for datasets, experiments, engines, finance assets, forecasts, scenarios, backtests.
- Session/token authentication, permissions, pagination, structured errors.
- Optional OpenAPI schema.
- Security hardening: headers, upload limits, parser audit, error handling, logging.
- Backup script and demo seeding.

**Frontend slice**
- Consistent loading/error states across pages.
- Final navigation and empty states.
- Full demo dataset loaded.

**Viewable verification:** browsable API works with a logged-in session; the full end-to-end demo runs (import → statistics → experiment → chart → forecast → scenario → backtest); test suite is green.

**Automated checks:** full suite, coverage report, acceptance checklist execution, security suite.

**Done when:** all 17 acceptance criteria pass, docs and progress are current, and `v0.1.0` is tagged. — **Gate G8**.

---

## 17. Acceptance criteria coverage

| SRS MVP checklist item | Covered by |
|---|---|
| Application starts locally using Django | Day 2 |
| User can log in | Day 4 |
| User can create and manage datasets | Days 6–8 |
| User can upload CSV and Excel files | Day 7 |
| User can preview imported data | Day 8 |
| User can select numerical columns | Days 8, 11 |
| User can perform descriptive statistical calculations | Day 11 |
| User can perform probability calculations | Day 13 |
| User can run regression and correlation analysis | Day 12 |
| User can create mathematical experiments | Day 16 |
| Experiment inputs and results are stored | Day 17 |
| User can view previous experiments | Day 18 |
| User can visualize results through charts | Days 19–21 |
| User can export experiment results | Days 18, 21 |
| Mathematical engines work independently of Django views | Days 9–15, enforced by import guard |
| All initial mathematical modules have automated tests | Continuous from Day 9; gate on Day 15 |
| A sample financial dataset can be analyzed without changing the engines | Days 22–25 |

Random variables, the discrete/continuous distribution catalog, sampling methods and
expanded inference are covered by Days 13–14 and map to the existing probability and
statistics acceptance items; the 17-item SRS checklist is unchanged.

---

## 18. Deferred backlog (v0.2+)

| Item | Target version | Notes |
|---|---|---|
| News, event, sentiment, NLP | v0.2 | Schema and adapter interfaces already accommodate it |
| Fundamentals and macro feeds | v0.2 | Provider adapters added without domain changes |
| Market regime detection | v0.2 | Uses clustering/HMM in the ML engine |
| Model ensembles and calibration upgrades | v0.2 | Needs registry and evaluation maturity |
| Automated research and hyperparameter search | v0.3 | Builds on experiments and ML registry |
| Portfolio optimization and positions UI | v0.3 | Finance services and models scaffolded |
| Machine learning boosters and deep learning | v0.3 | Optional dependencies in `future.txt` |
| React + TypeScript frontend | v0.3 | Same services, DRF contract already present |
| Paper trading and broker integration | v0.4 | Requires explicit enablement and risk controls |
| Live execution | v0.5 | Legal, operational, and safety review required |

---

## 19. Risk register and cut order

| Risk | Impact | Mitigation |
|---|---|---|
| Scope creep into news/portfolio/React | Miss Day 30 | Deferred list is contractual; no scope additions without removing equal work |
| Provider outages or rate limits | Ingestion blocked | Manual/CSV fallback adapter; cache; retries; clear errors |
| Overfitting or misleading results | Research invalid | Chronological splits, walk-forward, calibration, honest provenance |
| Data leakage | False confidence | Strict time alignment; review checklist on all finance features |
| Computation blocking the UI | Poor usability | JobService from Day 19; path-count and timeout guards |
| Parser security hole | Arbitrary execution | Allowlist AST parser; blocking security tests |
| Migrations breaking stored history | Lost reproducibility | Versioned datasets/engines; no destructive migrations without backup |
| Falling behind schedule | Incomplete release | Cut order below |

**Cut order if behind (latest first):** Day 29 backtest surface → Day 28 calibration charts (keep metrics) → Day 25 rolling correlation/lead-lag (keep matrix and risk) → Day 21 gallery (keep charts) → Day 20 chart variety (keep histogram/heatmap) → Day 26 optional ML baselines. Never cut: engine tests, parser security, provenance, dataset versioning, auth, or the import guard.

---

## 20. Progress, reporting, and release

### 20.1 Daily evidence

- `docs/BUILD_LOG.md` entry: date, day number, built items, verification URL, test result, known gaps.
- `docs/progress/day-NN.png`: screenshot of the day's page.
- `/progress/` page: current phase, completed days, gates passed, acceptance checklist status.

### 20.2 Weekly review

At the end of Days 7, 14, 21, and 28: verify the gate, run the full suite, re-read the SRS acceptance list, update risk status, and confirm the next week's scope.

### 20.3 Release checklist (Day 30)

1. All 17 acceptance criteria checked with evidence.
2. `make check` green; coverage reported.
3. Clean-clone install and run verified.
4. Seed/demo data reproducible.
5. Security suite green, including parser and upload tests.
6. Documentation current: architecture, database, engine interface, API, testing, changelog.
7. Backup script verified.
8. `v0.1.0` tagged and release notes written.

### 20.4 Post-release direction

Immediate next candidates, in order: news/event ingestion with structured extraction, regime detection, model ensembles and calibration improvements, portfolio research, then a React frontend against the existing API. Each builds on the v0.1.0 contracts without reopening engine architecture.
