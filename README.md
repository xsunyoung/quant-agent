# QuantPilot AI

An AI-assisted quantitative research workspace for systematic strategy experiments. It combines Streamlit, Plotly, a reproducible Python backtesting core, optional AKShare market data, LangGraph orchestration and an optional local Ollama model.

> Research software only. No brokerage integration, live orders, personalized investment advice or return guarantees.

## Capabilities

- Bilingual English / Simplified Chinese Streamlit dashboard.
- Daily OHLCV ingestion through yfinance (international tickers) or optional AKShare (mainland China A-shares).
- Data normalization, validation and technical features (SMA, RSI, MACD, returns, volatility and momentum).
- Long-only cross-sectional momentum and RSI mean reversion with equal-weight top-N allocation.
- One-session-lagged holdings and turnover-based fee/slippage accounting.
- CAGR, Sharpe, volatility, maximum drawdown and benchmark-relative metrics.
- LangGraph workflow: plan → data → backtest → risk → optional local LLM analysis → report.
- Optional privacy-first Ollama commentary; when enabled, research prompts and result summaries are sent only to the configured Ollama endpoint.
- Downloadable CSV results and Markdown research reports.
- Docker deployment and deterministic unit tests.

## Quick start

Python 3.11 recommended.

**Windows:** double-click `run_windows.bat`.

**macOS/Linux:** run `bash run_local.sh`.

Manual setup:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev,agent]"
pytest
streamlit run app/dashboard.py
```

## Data providers

- **yfinance**: international symbols such as SPY, QQQ, AAPL. The app requests auto-adjusted daily prices.
- **AKShare**: mainland China A-share codes such as 600000 and 000001. Install with `pip install -e ".[china-data]"`. AKShare source availability, exchange coverage and terms are subject to the provider.

Use a benchmark from the same market and data source as the investable universe. Data provider end-date conventions are handled separately by the dashboard.

## Local Ollama (optional)

1. Install Ollama from https://ollama.com.
2. Start the Ollama service.
3. Pull a model, for example: `ollama pull qwen2.5:7b`.
4. Run QuantPilot locally and enable **Local AI** in the sidebar.
5. Keep the default URL `http://localhost:11434`, or set `OLLAMA_BASE_URL` to a reachable Ollama endpoint.

The deterministic backtest works without Ollama. If Ollama is unavailable, the workflow still produces the metrics and report with an explanatory status. In a remote deployment, localhost refers to the app host/container, not the user's laptop; configure a private reachable Ollama endpoint or leave local AI disabled.

## Docker

```bash
docker compose up --build
```

Open http://localhost:8501.

To run Ollama as an optional Compose service:

```bash
docker compose --profile local-ai up --build
docker compose exec ollama ollama pull qwen2.5:7b
```

Then enable Local AI in the app. The Compose profile exposes Ollama only within the Compose network; do not expose its port publicly without appropriate access controls.

## First experiment

For US ETFs, try universe `QQQ, IWM, DIA, XLK, XLF`, benchmark `SPY`, momentum lookback 126 sessions, skip recent 21 sessions, top-N 3. For mainland China, select AKShare and enter A-share codes with a same-market benchmark.

The momentum strategy ranks assets by lagged returns; RSI mean reversion selects oversold assets (RSI below 30). Both allocate equally to the top N positive-score assets and apply weights on the next session. In Agent mode, Auto strategy selection uses the local Ollama planner when enabled, otherwise a deterministic keyword fallback. The standard backtest defaults Auto to momentum. These are baseline research examples, not investment recommendations.

## Project structure

- `app/`: Streamlit UI
- `agents/`: LangGraph research workflow
- `quant/ai/`: local Ollama client
- `quant/data/`: data providers and validation
- `quant/features/`: technical indicators
- `quant/strategies/`: signals and momentum
- `quant/portfolio/`: portfolio construction and simulation
- `quant/backtesting/`: performance and benchmark metrics
- `quant/evaluation/`: chronological validation utilities
- `tests/`: deterministic tests
- `docs/`: product, architecture, deployment and release notes

## Research limitations

ETF history is not point-in-time constituent data. Survivorship and selection bias, corporate actions, missing observations, vendor revisions, trading calendars, liquidity, spreads, market impact and taxes can materially affect results. The cost model is illustrative. Walk-forward utilities are provided as validation scaffolding; model selection must occur only on training data. The local LLM explains supplied historical metrics and must not be treated as a source of market facts.
