"""Single source of truth for QuantLab build progress.

This module is intentionally free of Django imports so it can be consumed by:
  - the in-app `/progress/` page (from Day 3), and
  - `scripts/render_progress.py`, which regenerates `docs/PROGRESS.md`.

Update the statuses here as work completes; both surfaces stay in sync.

Status vocabulary: "done", "in_progress", "pending", "deferred".
"""

from __future__ import annotations

RELEASE = "v0.1.0"
CURRENT_DAY = 1

PHASES: list[dict] = [
    {"name": "Foundation", "days": "1-4", "gate": "G1"},
    {"name": "Platform data layer", "days": "5-8", "gate": "G2"},
    {"name": "Independent engines", "days": "9-15", "gate": "G3"},
    {"name": "Experiment system", "days": "16-18", "gate": "G4"},
    {"name": "Jobs and visualization", "days": "19-21", "gate": "G5"},
    {"name": "Finance domain", "days": "22-25", "gate": "G6"},
    {"name": "Prediction, simulation, evaluation, backtest", "days": "26-29", "gate": "G7"},
    {"name": "Release", "days": "30", "gate": "G8"},
]

DAYS: list[dict] = [
    {
        "day": 1,
        "phase": "Foundation",
        "title": "Repository, documentation, environment",
        "status": "done",
    },
    {
        "day": 2,
        "phase": "Foundation",
        "title": "Django project, Sqlite, health check",
        "status": "pending",
    },
    {
        "day": 3,
        "phase": "Foundation",
        "title": "Design system, layout, navigation, progress page",
        "status": "pending",
    },
    {"day": 4, "phase": "Foundation", "title": "Accounts and authentication", "status": "pending"},
    {
        "day": 5,
        "phase": "Platform data layer",
        "title": "Workspace, audit, admin, settings",
        "status": "pending",
    },
    {
        "day": 6,
        "phase": "Platform data layer",
        "title": "Dataset models and registry UI",
        "status": "pending",
    },
    {
        "day": 7,
        "phase": "Platform data layer",
        "title": "CSV, Excel, JSON import with validation",
        "status": "pending",
    },
    {
        "day": 8,
        "phase": "Platform data layer",
        "title": "Normalization, Parquet, preview, versioning, DatasetService",
        "status": "pending",
    },
    {
        "day": 9,
        "phase": "Independent engines",
        "title": "Engine framework and catalog",
        "status": "pending",
    },
    {
        "day": 10,
        "phase": "Independent engines",
        "title": "Mathematics engine and safe expression parser",
        "status": "pending",
    },
    {
        "day": 11,
        "phase": "Independent engines",
        "title": "Statistics: descriptive, dispersion, position, shape",
        "status": "pending",
    },
    {
        "day": 12,
        "phase": "Independent engines",
        "title": "Statistics: relationships and regression",
        "status": "pending",
    },
    {"day": 13, "phase": "Independent engines", "title": "Probability engine", "status": "pending"},
    {
        "day": 14,
        "phase": "Independent engines",
        "title": "Linear algebra and hypothesis testing",
        "status": "pending",
    },
    {"day": 15, "phase": "Independent engines", "title": "Time-series engine", "status": "pending"},
    {
        "day": 16,
        "phase": "Experiment system",
        "title": "Experiment models and creation UI",
        "status": "pending",
    },
    {
        "day": 17,
        "phase": "Experiment system",
        "title": "Execution pipeline and result pages",
        "status": "pending",
    },
    {
        "day": 18,
        "phase": "Experiment system",
        "title": "History, detail, re-run, compare, export",
        "status": "pending",
    },
    {
        "day": 19,
        "phase": "Jobs and visualization",
        "title": "Execution controls and chart foundation",
        "status": "pending",
    },
    {
        "day": 20,
        "phase": "Jobs and visualization",
        "title": "Statistical and relationship charts",
        "status": "pending",
    },
    {
        "day": 21,
        "phase": "Jobs and visualization",
        "title": "Visualization gallery and reports scaffold",
        "status": "pending",
    },
    {
        "day": 22,
        "phase": "Finance domain",
        "title": "Finance models, seed data, Market Explorer",
        "status": "pending",
    },
    {
        "day": 23,
        "phase": "Finance domain",
        "title": "Provider adapters and OHLCV ingestion",
        "status": "pending",
    },
    {
        "day": 24,
        "phase": "Finance domain",
        "title": "Feature engineering and Feature Studio",
        "status": "pending",
    },
    {
        "day": 25,
        "phase": "Finance domain",
        "title": "Cross-asset analysis and risk basics",
        "status": "pending",
    },
    {
        "day": 26,
        "phase": "Prediction, simulation, evaluation, backtest",
        "title": "Forecasting",
        "status": "pending",
    },
    {
        "day": 27,
        "phase": "Prediction, simulation, evaluation, backtest",
        "title": "Monte Carlo and scenarios",
        "status": "pending",
    },
    {
        "day": 28,
        "phase": "Prediction, simulation, evaluation, backtest",
        "title": "Forecast evaluation, walk-forward, calibration",
        "status": "pending",
    },
    {
        "day": 29,
        "phase": "Prediction, simulation, evaluation, backtest",
        "title": "Backtesting and decision support (thin slice)",
        "status": "pending",
    },
    {
        "day": 30,
        "phase": "Release",
        "title": "API, hardening, acceptance, release",
        "status": "pending",
    },
]

GATES: list[dict] = [
    {
        "gate": "G1",
        "day": 4,
        "theme": "Foundation",
        "result": "Register, log in, authenticated dashboard",
        "status": "pending",
    },
    {
        "gate": "G2",
        "day": 8,
        "theme": "Datasets",
        "result": "Upload, validate, preview, version",
        "status": "pending",
    },
    {
        "gate": "G3",
        "day": 15,
        "theme": "Engines",
        "result": "All core engines usable in the labs",
        "status": "pending",
    },
    {
        "gate": "G4",
        "day": 18,
        "theme": "Experiments",
        "result": "Reproducible runs, history, comparison",
        "status": "pending",
    },
    {
        "gate": "G5",
        "day": 21,
        "theme": "Visualization",
        "result": "Charts generated, saved, reopened",
        "status": "pending",
    },
    {
        "gate": "G6",
        "day": 25,
        "theme": "Finance",
        "result": "Real data, features, cross-asset, risk",
        "status": "pending",
    },
    {
        "gate": "G7",
        "day": 28,
        "theme": "Prediction",
        "result": "Forecast, scenarios, evaluation",
        "status": "pending",
    },
    {
        "gate": "G8",
        "day": 30,
        "theme": "Release",
        "result": "API, full demo, acceptance checklist, v0.1.0",
        "status": "pending",
    },
]

ACCEPTANCE: list[dict] = [
    {"item": "Application starts locally using Django", "status": "pending"},
    {"item": "User can log in to the application", "status": "pending"},
    {"item": "User can create and manage datasets", "status": "pending"},
    {"item": "User can upload CSV and Excel files", "status": "pending"},
    {"item": "User can preview imported data", "status": "pending"},
    {"item": "User can select numerical columns", "status": "pending"},
    {"item": "User can perform descriptive statistical calculations", "status": "pending"},
    {"item": "User can perform probability calculations", "status": "pending"},
    {"item": "User can run regression and correlation analysis", "status": "pending"},
    {"item": "User can create mathematical experiments", "status": "pending"},
    {"item": "Experiment inputs and results are stored", "status": "pending"},
    {"item": "User can view previous experiments", "status": "pending"},
    {"item": "User can visualize results through charts", "status": "pending"},
    {"item": "User can export experiment results", "status": "pending"},
    {"item": "Mathematical engines work independently of Django views", "status": "pending"},
    {"item": "All initial mathematical modules have automated tests", "status": "pending"},
    {
        "item": "A sample financial dataset can be analyzed without changing the engines",
        "status": "pending",
    },
]


def summary() -> dict:
    """Return aggregate counts used by the progress page and renderer."""
    done = sum(1 for d in DAYS if d["status"] == "done")
    gates_passed = sum(1 for g in GATES if g["status"] == "done")
    accepted = sum(1 for a in ACCEPTANCE if a["status"] == "done")
    return {
        "current_day": CURRENT_DAY,
        "total_days": len(DAYS),
        "days_done": done,
        "gates_total": len(GATES),
        "gates_passed": gates_passed,
        "acceptance_total": len(ACCEPTANCE),
        "acceptance_done": accepted,
    }
