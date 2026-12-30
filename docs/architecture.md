# Architecture

## Runtime components

- **UI:** bilingual Streamlit dashboard with Plotly charts, CSV downloads and Markdown reports.
- **Orchestration:** LangGraph state graph: constrained strategy planning (local Ollama when enabled, deterministic fallback otherwise) → provider fetch → strategy/backtest → benchmark risk → optional local Ollama commentary → report.
- **Data adapters:** yfinance for international symbols; optional AKShare adapter for mainland China A-shares. Both normalize to a common daily OHLCV schema.
- **Quant engine:** pandas/NumPy indicators, cross-sectional momentum, RSI mean reversion, long-only portfolio construction, lagged execution and turnover costs.
- **Evaluation:** deterministic pytest suite and chronological walk-forward split utility.
- **Deployment:** Docker image and optional Ollama Compose profile.

## Trust boundaries

The local LLM is used only to explain supplied historical metrics. It does not execute code, place trades, fetch arbitrary URLs or override deterministic backtest calculations. If Ollama is unavailable, the report still completes with a fallback notice. Never execute arbitrary LLM-generated Python.

## Current non-goals

No broker connection, live orders, futures margin/roll model, intraday data, authentication layer, persistent experiment database or production market-data SLA. For public/commercial deployment, add authentication, monitoring, licensed data, security controls and end-to-end validation.
