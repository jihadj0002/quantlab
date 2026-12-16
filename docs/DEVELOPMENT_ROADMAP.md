# Development Roadmap

The build follows the 30-day plan in `IMPLEMENTATION_PLAN.md` §16. This is the phase and gate map;
the live status lives in `docs/PROGRESS.md` (generated from `apps/core/progress_data.py`).

## Phases

| Days | Phase | Gate |
|---|---|---|
| 1–4 | Foundation | G1 |
| 5–8 | Platform data layer | G2 |
| 9–15 | Independent engines | G3 |
| 16–18 | Experiment system | G4 |
| 19–21 | Jobs and visualization | G5 |
| 22–25 | Finance domain | G6 |
| 26–29 | Prediction, simulation, evaluation, backtest | G7 |
| 30 | Release | G8 |

## Gates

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

## Daily protocol (mandatory)

1. Create branch `day-NN-<slug>`.
2. Implement the backend slice: models, migration, service, tests.
3. Implement the frontend slice: template, route, wiring to the service.
4. Run `make check` and fix all failures.
5. Start the server and open the day's verification URL.
6. Save a screenshot to `docs/progress/day-NN.png`.
7. Append the day's entry to `docs/BUILD_LOG.md`.
8. Update `apps/core/progress_data.py` (and regenerate `docs/PROGRESS.md`).
9. Commit and tag `day-NN`.
10. Never begin the next day with a failing server, failed tests, or an uncommitted migration.

## Cut order if behind (latest first)

Day 29 backtest surface → Day 28 calibration charts (keep metrics) → Day 25 rolling
correlation/lead-lag (keep matrix and risk) → Day 21 gallery (keep charts) → Day 20 chart variety
(keep histogram/heatmap) → Day 26 optional ML baselines.

**Never cut:** engine tests, parser security, provenance, dataset versioning, auth, import guard.
