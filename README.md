# QuantPilot AI

AI-powered quantitative research agent for US equities. This repository contains the V0.2 research prototype: market-data pipeline, technical indicators, strategy specifications, backtesting engine, Streamlit dashboard, and automated tests.

## Status

V0.2 is a research prototype. Synthetic fixtures are used in tests; live market data retrieval depends on external provider availability and licensing. No live trading or investment advice is provided.

## Quick start

```bash
python -m venv .venv
# Activate the environment, then:
pip install -e ".[dev]"
pytest
streamlit run app/dashboard.py
```

See `docs/` for the product requirements, architecture, and dataset design.