# QuantLab — Build Progress

_Generated from `apps/core/progress_data.py` on 2026-12-16._

- Target release: **v0.1.0**
- Current day: **1 / 30**
- Days complete: **1 / 30**
- Gates passed: **0 / 8**
- MVP acceptance: **0 / 17**

## Phases

| Phase | Days | Gate |
|---|---|---|
| Foundation | 1-4 | G1 |
| Platform data layer | 5-8 | G2 |
| Independent engines | 9-15 | G3 |
| Experiment system | 16-18 | G4 |
| Jobs and visualization | 19-21 | G5 |
| Finance domain | 22-25 | G6 |
| Prediction, simulation, evaluation, backtest | 26-29 | G7 |
| Release | 30 | G8 |

## Days

| Day | Phase | Task | Status |
|---|---|---|---|
| 1 | Foundation | Repository, documentation, environment | [x] done |
| 2 | Foundation | Django project, Sqlite, health check | [ ] pending |
| 3 | Foundation | Design system, layout, navigation, progress page | [ ] pending |
| 4 | Foundation | Accounts and authentication | [ ] pending |
| 5 | Platform data layer | Workspace, audit, admin, settings | [ ] pending |
| 6 | Platform data layer | Dataset models and registry UI | [ ] pending |
| 7 | Platform data layer | CSV, Excel, JSON import with validation | [ ] pending |
| 8 | Platform data layer | Normalization, Parquet, preview, versioning, DatasetService | [ ] pending |
| 9 | Independent engines | Engine framework and catalog | [ ] pending |
| 10 | Independent engines | Mathematics engine and safe expression parser | [ ] pending |
| 11 | Independent engines | Statistics: descriptive, dispersion, position, shape | [ ] pending |
| 12 | Independent engines | Statistics: relationships and regression | [ ] pending |
| 13 | Independent engines | Probability engine | [ ] pending |
| 14 | Independent engines | Linear algebra and hypothesis testing | [ ] pending |
| 15 | Independent engines | Time-series engine | [ ] pending |
| 16 | Experiment system | Experiment models and creation UI | [ ] pending |
| 17 | Experiment system | Execution pipeline and result pages | [ ] pending |
| 18 | Experiment system | History, detail, re-run, compare, export | [ ] pending |
| 19 | Jobs and visualization | Execution controls and chart foundation | [ ] pending |
| 20 | Jobs and visualization | Statistical and relationship charts | [ ] pending |
| 21 | Jobs and visualization | Visualization gallery and reports scaffold | [ ] pending |
| 22 | Finance domain | Finance models, seed data, Market Explorer | [ ] pending |
| 23 | Finance domain | Provider adapters and OHLCV ingestion | [ ] pending |
| 24 | Finance domain | Feature engineering and Feature Studio | [ ] pending |
| 25 | Finance domain | Cross-asset analysis and risk basics | [ ] pending |
| 26 | Prediction, simulation, evaluation, backtest | Forecasting | [ ] pending |
| 27 | Prediction, simulation, evaluation, backtest | Monte Carlo and scenarios | [ ] pending |
| 28 | Prediction, simulation, evaluation, backtest | Forecast evaluation, walk-forward, calibration | [ ] pending |
| 29 | Prediction, simulation, evaluation, backtest | Backtesting and decision support (thin slice) | [ ] pending |
| 30 | Release | API, hardening, acceptance, release | [ ] pending |

## Gates

| Gate | Day | Theme | Demonstrable result | Status |
|---|---|---|---|---|
| G1 | 4 | Foundation | Register, log in, authenticated dashboard | [ ] pending |
| G2 | 8 | Datasets | Upload, validate, preview, version | [ ] pending |
| G3 | 15 | Engines | All core engines usable in the labs | [ ] pending |
| G4 | 18 | Experiments | Reproducible runs, history, comparison | [ ] pending |
| G5 | 21 | Visualization | Charts generated, saved, reopened | [ ] pending |
| G6 | 25 | Finance | Real data, features, cross-asset, risk | [ ] pending |
| G7 | 28 | Prediction | Forecast, scenarios, evaluation | [ ] pending |
| G8 | 30 | Release | API, full demo, acceptance checklist, v0.1.0 | [ ] pending |

## MVP acceptance criteria

1. [ ] Application starts locally using Django
2. [ ] User can log in to the application
3. [ ] User can create and manage datasets
4. [ ] User can upload CSV and Excel files
5. [ ] User can preview imported data
6. [ ] User can select numerical columns
7. [ ] User can perform descriptive statistical calculations
8. [ ] User can perform probability calculations
9. [ ] User can run regression and correlation analysis
10. [ ] User can create mathematical experiments
11. [ ] Experiment inputs and results are stored
12. [ ] User can view previous experiments
13. [ ] User can visualize results through charts
14. [ ] User can export experiment results
15. [ ] Mathematical engines work independently of Django views
16. [ ] All initial mathematical modules have automated tests
17. [ ] A sample financial dataset can be analyzed without changing the engines
