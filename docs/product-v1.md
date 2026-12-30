# QuantPilot AI — Product V1

## Product promise

A reproducible quantitative research workspace for testing daily-bar systematic strategy hypotheses with explicit assumptions, benchmark comparison, risk reporting and optional local AI commentary.

## User journey

1. Choose market-data provider, investable universe and benchmark.
2. Choose cross-sectional momentum or RSI mean reversion.
3. Configure dates, lookback, skip period, top-N and transaction costs.
4. Fetch and normalize daily market data.
5. Compute lag-safe strategy scores and construct target weights.
6. Apply weights one session later and deduct turnover-based costs.
7. Review portfolio/benchmark metrics and charts.
8. Optionally use local Ollama to explain the historical results.
9. Download CSV data and a Markdown research report.

## V1 acceptance

- Dashboard launches locally and supports English / Simplified Chinese.
- yfinance is available by default; AKShare is an optional A-share provider.
- Momentum and RSI mean-reversion strategies are configurable.
- Backtests use lagged weights and apply transaction costs on position changes.
- Outputs include portfolio/benchmark metrics, equity curve, allocation and downloadable artifacts.
- Agent workflow completes without Ollama; local AI failure does not break deterministic results.
- Invalid data/configuration is surfaced rather than silently treated as valid.
- Tests run in GitHub Actions.

## Limitations

No live trading, point-in-time equity constituents, realistic market impact, taxes, shorting, intraday execution, futures contract/margin/roll modeling or production-grade data entitlement. Historical performance is not a forecast or recommendation.
