# Changelog

## 0.4.0 — Quant research agent increment

- Added optional AKShare daily A-share data adapter alongside yfinance.
- Added OHLCV normalization and validation, including candle consistency checks.
- Added RSI mean-reversion strategy alongside cross-sectional momentum.
- Added constrained local Ollama strategy planning with deterministic fallback.
- Added local Ollama research commentary with graceful failure handling.
- Added bilingual strategy/provider controls and report downloads.
- Hardened Docker runtime with a non-root user and loopback-only Compose port binding.
- Added Windows/macOS/Linux local startup scripts and expanded CI checks.
- Updated architecture, product, data and deployment documentation.

## 0.2.0 — Research prototype

- Added daily OHLCV ingestion, technical indicators and cross-sectional momentum.
- Added lagged cost-aware portfolio backtesting and benchmark/risk metrics.
- Added Streamlit dashboard and initial LangGraph workflow.
