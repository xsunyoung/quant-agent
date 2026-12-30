# QuantPilot Agent Workflow

The optional LangGraph workflow is implemented in `agents/graph.py`.

1. Planner: validates/defaults a constrained research configuration.
2. Data: fetches daily bars and constructs the investable price matrix.
3. Backtest: computes cross-sectional momentum, top-N target weights, and a lagged cost-aware simulation.
4. Risk: compares the strategy with the selected benchmark.
5. Report: creates a reproducible Markdown report with assumptions and limitations.

Install optional dependencies with `pip install -e ".[agent]"`. The graph does not execute arbitrary LLM-generated Python. The current planner is deterministic; a future LLM planner can propose a structured config, which must be schema-validated before execution.
