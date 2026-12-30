# Architecture

- **UI:** Streamlit research workspace.
- **API (future):** FastAPI task endpoints.
- **Orchestration:** LangGraph state graph; LLM plans and summarizes, deterministic Python tools calculate.
- **Quant engine:** pandas/NumPy data pipeline, indicators, strategy signals, backtest and risk metrics.
- **Persistence (future):** PostgreSQL for tasks/configurations/results; Parquet for market data.
- **Evaluation:** pytest, walk-forward and out-of-sample experiments.

Safety boundary: generated strategy requests are parsed into a constrained schema. Never execute arbitrary LLM-generated Python. Any future execution environment must be sandboxed.
