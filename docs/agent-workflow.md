# QuantPilot Agent Workflow

The LangGraph workflow is implemented in `agents/graph.py`.

1. **Planner:** validates a constrained config, applies safe defaults and selects momentum or RSI mean reversion. A natural-language mean-reversion request selects the RSI strategy unless an explicit strategy is supplied.
2. **Data:** retrieves daily OHLCV from yfinance or optional AKShare and constructs the investable price matrix.
3. **Backtest:** computes scores, selects top-N positive candidates, assigns equal weights and applies holdings with a one-session lag plus turnover costs.
4. **Risk:** aligns the strategy with its benchmark and computes return, CAGR, Sharpe, volatility, drawdown and active-risk metrics.
5. **Local LLM (optional):** sends only the research question and summarized metrics to the configured Ollama endpoint. No cloud LLM provider is used.
6. **Report:** creates a Markdown report with methodology, metrics, commentary and limitations.

Install the graph dependency with `pip install -e ".[agent]"`. Install AKShare with `pip install -e ".[china-data]"`. Ollama is optional and runs separately. If it is disabled or unreachable, deterministic calculations and report generation continue.

The LLM does not author executable strategy code. Strategy implementations remain reviewed Python functions behind a constrained configuration.
