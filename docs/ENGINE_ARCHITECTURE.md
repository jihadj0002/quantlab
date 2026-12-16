# Engine Architecture

Engines are **independent Python packages** under `engines/`. Django uses them, but they must not
be Django applications internally and must never import Django, apps, domains or integrations.

## Why

The engines must be usable from Django, a Python REPL, a Jupyter notebook, a future React backend,
another Python project, or a future AI agent. They receive generic numerical data and return
structured results.

## Engines and scope

| Engine | Scope | Introduced |
|---|---|---|
| Mathematics | arithmetic, algebra, calculus, numeric diff/integration, root finding, basic optimization, safe expression parser | Day 10 |
| Statistics | central tendency, dispersion, position, shape, covariance/correlation, regression | Days 11–12 |
| Probability | distributions, conditional/joint, Bayes, confidence intervals, sampling | Day 13 |
| Linear algebra | matrix/vector ops, inverse, determinant, eigen, SVD, PCA | Day 14 |
| Hypothesis testing | t/z/chi-square | Day 14 |
| Time series | moving averages, EMA, rolling stats, differencing, stationarity, decomposition, AR/ARIMA, GARCH | Day 15 |
| Optimization | gradient descent, golden section, constrained basics | Day 10/15 |
| Simulation | Monte Carlo, GBM, bootstrap, scenario generation | Day 27 |
| Machine learning | registry and evaluation scaffolding; sklearn baseline optional | Day 26 |

## Shared contract

Every engine operation provides:

- **Metadata:** name, category, version, description, supported inputs, parameter schema, output schema.
- **Validation:** checks input types, shapes, missing values and parameter ranges before compute.
- **Execution:** accepts generic data and parameters; returns the standard result envelope.
- **Errors:** typed validation/computation errors, never raw exceptions.
- **Tests:** documented examples and unit tests against known numerical values.

See `docs/ENGINE_INTERFACE.md` for the envelope and registry details.

## Registry and catalog

The code registry is the source of truth. A management command syncs it into the `EngineRegistry`
table for display and experiment validation. The `/engines/` page is generated from the registry,
proving the UI is decoupled from individual algorithms.

## Import guard

A blocking test under `tests/security/` parses every module in `engines/` and fails if it imports
`django`, `apps`, `domains` or `integrations`. This is a release gate (never cut).
