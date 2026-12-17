"""Sidebar navigation model (SRS §18).

Single source for the application shell navigation and the placeholder routes.
Each item maps to a real URL name so no navigation entry is ever a dead link.
`day` is the planned implementation day, shown on placeholder pages.
"""

from __future__ import annotations

NAV_GROUPS: list[dict] = [
    {
        "label": None,
        "items": [
            {"label": "Overview", "url_name": "landing", "path": "", "day": 3},
        ],
    },
    {
        "label": "Datasets",
        "items": [
            {"label": "Datasets", "url_name": "datasets", "path": "datasets/", "day": 6},
        ],
    },
    {
        "label": "Mathematical Laboratory",
        "items": [
            {
                "label": "Mathematics",
                "url_name": "lab_mathematics",
                "path": "lab/mathematics/",
                "day": 10,
            },
            {
                "label": "Statistics",
                "url_name": "lab_statistics",
                "path": "lab/statistics/",
                "day": 11,
            },
            {
                "label": "Probability",
                "url_name": "lab_probability",
                "path": "lab/probability/",
                "day": 13,
            },
            {
                "label": "Linear Algebra",
                "url_name": "lab_linear_algebra",
                "path": "lab/linear-algebra/",
                "day": 14,
            },
            {
                "label": "Numerical Methods",
                "url_name": "lab_numerical_methods",
                "path": "lab/numerical-methods/",
                "day": 10,
            },
            {
                "label": "Optimization",
                "url_name": "lab_optimization",
                "path": "lab/optimization/",
                "day": 15,
            },
            {
                "label": "Time Series",
                "url_name": "lab_time_series",
                "path": "lab/time-series/",
                "day": 15,
            },
            {"label": "Engines", "url_name": "engines", "path": "engines/", "day": 9},
        ],
    },
    {
        "label": "Experiments",
        "items": [
            {"label": "Experiments", "url_name": "experiments", "path": "experiments/", "day": 16},
        ],
    },
    {
        "label": "Visualizations",
        "items": [
            {
                "label": "Visualizations",
                "url_name": "visualizations",
                "path": "visualizations/",
                "day": 19,
            },
        ],
    },
    {
        "label": "Financial Intelligence",
        "items": [
            {
                "label": "Market Explorer",
                "url_name": "finance_assets",
                "path": "finance/assets/",
                "day": 22,
            },
            {
                "label": "Features",
                "url_name": "finance_features",
                "path": "finance/features/",
                "day": 24,
            },
            {
                "label": "Correlation",
                "url_name": "finance_correlation",
                "path": "finance/correlation/",
                "day": 25,
            },
            {"label": "Risk", "url_name": "finance_risk", "path": "finance/risk/", "day": 25},
            {
                "label": "Forecasting",
                "url_name": "finance_forecasts",
                "path": "finance/forecasts/",
                "day": 26,
            },
            {
                "label": "Scenarios",
                "url_name": "finance_scenarios",
                "path": "finance/scenarios/",
                "day": 27,
            },
            {
                "label": "Backtesting",
                "url_name": "finance_backtests",
                "path": "finance/backtests/",
                "day": 29,
            },
            {
                "label": "Opportunities",
                "url_name": "finance_opportunities",
                "path": "finance/opportunities/",
                "day": 29,
            },
            {
                "label": "Data Sources",
                "url_name": "data_sources",
                "path": "data-sources/",
                "day": 23,
            },
        ],
    },
    {
        "label": "Reports",
        "items": [
            {"label": "Reports", "url_name": "reports", "path": "reports/", "day": 21},
        ],
    },
    {
        "label": "Workspace",
        "items": [
            {
                "label": "Workspaces",
                "url_name": "workspace_list",
                "path": "workspaces/",
                "day": 5,
            },
            {
                "label": "Audit Log",
                "url_name": "audit_log",
                "path": "audit/",
                "day": 5,
            },
        ],
    },
    {
        "label": "Settings",
        "items": [
            {"label": "Settings", "url_name": "settings", "path": "settings/", "day": 5},
            {"label": "Build Progress", "url_name": "progress", "path": "progress/", "day": 3},
        ],
    },
]


def all_items() -> list[dict]:
    """Flatten every navigation item into a single list."""
    return [item for group in NAV_GROUPS for item in group["items"]]
