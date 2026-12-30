# QuantPilot AI

AI-assisted quantitative research platform for US equities.

QuantPilot turns a systematic investing hypothesis into a reproducible experiment: market data → signal construction → portfolio weights → cost-aware backtest → benchmark and risk review.

> Research prototype only. No live trading, brokerage integration, personalized investment advice, or return guarantees.

## Features
- Daily OHLCV ingestion via yfinance (prototype source; subject to provider terms and availability).
- Data validation and technical indicators (SMA, RSI, MACD, returns, volatility, momentum).
- Long-only cross-sectional momentum and equal-weight top-N portfolio construction.
- Lagged target weights and turnover-based fees/slippage.
- CAGR, Sharpe, volatility, maximum drawdown and benchmark comparison.
- Chronological walk-forward split utility.
- Streamlit dashboard with downloadable results.
- Deterministic unit tests and GitHub Actions CI.

## Quick start
Python 3.10+ recommended.

    python -m venv .venv
    # Windows: .venv\\Scripts\\activate
    # macOS/Linux: source .venv/bin/activate
    pip install -e ".[dev]"
    pytest
    streamlit run app/dashboard.py

## First experiment
In the dashboard choose an ETF universe such as SPY, QQQ, IWM, DIA, XLK, XLF, set SPY as benchmark, choose a date range, then run research. The baseline ranks assets by lagged momentum (default 126 sessions, skipping latest 21), allocates equally to top N positive-score assets and applies weights next session.

## Layout
- app/: Streamlit UI
- quant/data/: market data ingestion and validation
- quant/features/: technical features
- quant/strategies/: signals
- quant/portfolio/: portfolio construction and simulation
- quant/backtesting/: backtest and metrics
- quant/evaluation/: chronological validation
- tests/: deterministic tests

## Research caveats
ETF history is not a point-in-time constituent dataset. Results may be affected by selection bias, corporate actions, missing observations, vendor revisions, trading calendars, liquidity, spreads, market impact and taxes. The simple cost model is illustrative. Walk-forward utilities are scaffolding; model selection must occur on training data only.
