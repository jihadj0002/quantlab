# Finance Domain

The finance domain is the **first consumer** of the platform. It owns finance rules but delegates all
computation to the engines. It must never place finance logic inside engines.

## Assets

Assets are categorized: crypto, stock, ETF, index, commodity, forex, other. Listings bind an asset to
an exchange, a ticker and a verified listing status.

Seed data: BTC, ETH, NVDA, AAPL, TSLA, SPCX, XAU, SPX — with listing status stored explicitly rather
than assumed (e.g. a ticker is not automatically an actively tradable instrument).

## Market data

OHLCV observations at 1 hour, 1 day and 1 week initially, with per-listing calendars and
timezone-aware timestamps. Ingestion is idempotent and records source lineage and quality flags.

Provider strategy: one adapter per provider with a capability-declaring interface. Initial
providers: CoinGecko (crypto, no API key) and a manual/CSV adapter. Additional providers are added
without touching finance rules.

## Features

Feature definitions are versioned and reusable. Built-in features: percentage and log returns,
rolling means and volatility, momentum, RSI, moving-average distance, lagged variables, rolling
extrema. Custom features use the restricted parser.

## Forecasting and scenarios

- **Forecasting** selects a model, trains on a chronological window, produces a point forecast and an
  interval, and stores provenance.
- **Scenarios** simulate distributions of possible futures (Monte Carlo/GBM/bootstrap) and produce
  percentile bands, probability above a target and below a threshold.
- **Evaluation** compares stored forecasts to realized outcomes: directional accuracy, MAE, RMSE,
  MAPE, Brier score, log loss, calibration, interval coverage.

## Risk

Volatility, maximum drawdown, Sharpe, Sortino, VaR, CVaR, exposure, correlation risk, scenario risk.

## Backtesting and decision support

Backtesting: strategy definition (e.g. MA crossover), chronological execution, fees, slippage,
position sizing, performance metrics, equity/drawdown series, benchmark comparison, walk-forward.

Decision support classifies candidates as **Strong / Potential / Weak / Rejected / Insufficient
data**, with reasons — never a bare BUY/SELL signal.

## Guardrails

- Chronological splits; no random train/test for time series.
- No look-ahead / data leakage.
- Realistic transaction costs and execution assumptions.
- Store original forecasts for honest back-evaluation.
