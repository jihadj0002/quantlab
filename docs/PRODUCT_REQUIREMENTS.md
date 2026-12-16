# Product Requirements

QuantLab is a **modular quantitative research, mathematical computing and financial intelligence
platform**. It is built as a general-purpose computational platform whose first application domain
is finance.

## Product identity

- **Working name:** QuantLab
- **Category:** Modular quantitative research, mathematical computing and financial intelligence.
- **Operating environment:** Local-first (a browser against `127.0.0.1`).
- **Positioning:** a research environment, not a trading bot. Financial analysis is a *consumer* of
  reusable computational engines.

## Primary objectives

1. Collect numerical and non-numerical datasets.
2. Store and organize datasets independently of their sources.
3. Perform reusable mathematical and statistical operations.
4. Let users create reproducible mathematical experiments.
5. Build and execute statistical models.
6. Generate predictions and probability distributions.
7. Simulate possible future scenarios.
8. Evaluate model performance.
9. Visualize results.
10. Provide a financial analysis environment.
11. Eventually support portfolio research, strategy testing and paper trading.
12. Allow new computational domains without rebuilding existing engines.

## Explicitly out of scope for v0.1.0

- Real trade execution, brokerage accounts, live broker APIs.
- Cloud hosting requirement.
- AI provider dependency or autonomous agents.
- React frontend (deferred to v0.3).
- Claims that a forecast is accurate merely because a model produced it.

## Users and value

The value of QuantLab is not perfect prediction. It is the ability to **systematically collect
evidence, test hypotheses, estimate uncertainty, evaluate models and make better-informed
decisions**, with every result reproducible and traceable to its data and engine versions.

## Success definition

v0.1.0 is complete when all 17 SRS MVP acceptance criteria are demonstrably true (see
`docs/PROGRESS.md`) and the research flow runs end to end: dataset import → analysis → reproducible
experiment → visualization → financial data → features → risk → forecast → scenario → evaluation →
thin backtest/decision support.
