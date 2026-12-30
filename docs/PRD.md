# Product Requirements — QuantPilot AI

## Product
QuantPilot AI is a research copilot for systematic US-equity strategy research. It converts a natural-language research question into a validated experiment plan, data request, strategy configuration, backtest, risk review, and reproducible report.

## Users
- Quantitative researchers validating hypotheses.
- Quant analysts comparing systematic strategies.
- FinTech engineers prototyping research workflows.

## V1 scope
1. Daily OHLCV data ingestion and validation.
2. Deterministic technical feature generation.
3. Parameterized strategy specifications (SMA crossover and momentum baseline).
4. Backtesting with fees and slippage assumptions.
5. Performance and risk metrics against a benchmark.
6. Agent orchestration scaffold and research report.

## Non-goals
No brokerage integration, live orders, personalized investment advice, or claims of future returns.

## Acceptance criteria
- Invalid, empty, duplicated, or unsorted market data is detected.
- Strategy parameters are schema-validated.
- Backtest uses signals available before the return period (no same-bar look-ahead).
- Fees and slippage are applied to turnover.
- Metrics handle zero volatility and insufficient observations.
- Tests use deterministic synthetic data.
