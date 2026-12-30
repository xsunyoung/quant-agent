from __future__ import annotations

from datetime import date

from langgraph.graph import StateGraph, START, END

from agents.state import QuantResearchState
from quant.ai.ollama import generate_local_analysis, generate_local_plan
from quant.data.loader import load_market_data
from quant.strategies.cross_sectional import momentum_scores
from quant.strategies.mean_reversion import mean_reversion_scores
from quant.portfolio.engine import equal_weight_top_n, run_portfolio_backtest
from quant.backtesting.benchmark import compare_to_benchmark


def plan_research(state: QuantResearchState) -> dict:
    config = dict(state.get("config") or {})
    query = state.get("query", "")
    config.setdefault("tickers", ["QQQ", "IWM", "DIA", "XLK", "XLF"])
    config.setdefault("benchmark", "SPY")
    config.setdefault("start", "2018-01-01")
    config.setdefault("end", date.today().isoformat())
    config.setdefault("lookback", 126)
    config.setdefault("skip_recent", 21)
    config.setdefault("top_n", 3)
    config.setdefault("fee_bps", 5.0)
    config.setdefault("slippage_bps", 5.0)
    config.setdefault("data_source", "yfinance")
    config.setdefault("ollama_enabled", False)
    if "strategy" not in config:
        if config["ollama_enabled"]:
            try:
                plan = generate_local_plan(
                    query, model=config.get("ollama_model", "qwen2.5:7b"),
                    base_url=config.get("ollama_base_url", "http://localhost:11434"),
                )
                config["strategy"] = plan["strategy"]
                config["planner_rationale"] = plan["rationale"]
            except RuntimeError as exc:
                config["planner_rationale"] = f"Local planner unavailable; deterministic fallback used. {exc}"
        if "strategy" not in config:
            requested_mean_reversion = any(
                term in query.lower() for term in ("mean reversion", "mean-reversion", "均值回归", "rsi")
            )
            config["strategy"] = "mean_reversion" if requested_mean_reversion else "momentum"
    if config["data_source"] not in {"yfinance", "akshare", "demo"}:
        raise ValueError("data_source must be demo, yfinance or akshare")
    if config["strategy"] not in {"momentum", "mean_reversion"}:
        raise ValueError("strategy must be momentum or mean_reversion")
    if not config["tickers"]:
        raise ValueError("At least one investable ticker is required")
    if config["lookback"] <= config["skip_recent"] or config["skip_recent"] < 0:
        raise ValueError("Require lookback > skip_recent >= 0")
    if config["top_n"] <= 0:
        raise ValueError("top_n must be positive")
    config["strategy_note"] = (
        "Long-only cross-sectional momentum, equal-weight top-N."
        if config["strategy"] == "momentum"
        else "Long-only RSI mean reversion: rank oversold assets (RSI below 30) and equal-weight top-N; weights apply next session."
    )
    if config.get("planner_rationale"):
        config["strategy_note"] += " Planner rationale: " + config["planner_rationale"]
    return {"config": config, "errors": []}


def fetch_data(state: QuantResearchState) -> dict:
    c = state["config"]
    tickers = list(dict.fromkeys(c["tickers"] + [c["benchmark"]]))
    raw = load_market_data(tickers, c["start"], c["end"], source=c["data_source"])
    close = raw.pivot(index="date", columns="ticker", values="close").sort_index()
    if c["benchmark"] not in close:
        raise ValueError(f"Benchmark {c['benchmark']} unavailable")
    assets = [t for t in c["tickers"] if t != c["benchmark"] and t in close.columns]
    if not assets:
        raise ValueError("No investable assets returned by data provider")
    prices = close[assets].dropna(how="all").ffill()
    return {"market_data": raw, "prices": prices, "benchmark_prices": close[c["benchmark"]]}


def build_and_backtest(state: QuantResearchState) -> dict:
    c, prices = state["config"], state["prices"]
    if c["strategy"] == "mean_reversion":
        scores = mean_reversion_scores(prices, period=14, oversold_threshold=30.0)
    else:
        scores = momentum_scores(prices, c["lookback"], c["skip_recent"])
    weights = equal_weight_top_n(scores, c["top_n"])
    result = run_portfolio_backtest(prices, weights, c["fee_bps"], c["slippage_bps"])
    return {"scores": scores, "weights": weights, "backtest": result}


def evaluate_risk(state: QuantResearchState) -> dict:
    benchmark_returns = state["benchmark_prices"].pct_change().reindex(state["backtest"].index).fillna(0)
    return {"comparison": compare_to_benchmark(state["backtest"]["portfolio_return"], benchmark_returns)}


def analyze_with_local_llm(state: QuantResearchState) -> dict:
    c = state["config"]
    if not c.get("ollama_enabled", False):
        return {"ai_analysis": "Local LLM analysis is disabled. Enable Ollama in the dashboard to generate private, local commentary."}
    s, b = state["comparison"]["strategy"], state["comparison"]["benchmark"]
    prompt = f"""Research question: {state.get('query', 'Cross-sectional momentum research')}
Data source: {c['data_source']} (demo means synthetic prices only)
Universe: {', '.join(c['tickers'])}; benchmark: {c['benchmark']}
Period: {c['start']} to {c['end']}
Strategy: {c['strategy_note']}
Strategy metrics: {s}
Benchmark metrics: {b}
Observations: {state['comparison']['observations']}
Explain what the historical comparison does and does not show. Discuss drawdown, risk, sample limitations, and avoid forecasts."""
    try:
        return {"ai_analysis": generate_local_analysis(
            prompt, model=c.get("ollama_model", "qwen2.5:7b"),
            base_url=c.get("ollama_base_url", "http://localhost:11434"),
        )}
    except RuntimeError as exc:
        return {"ai_analysis": f"Local LLM unavailable: {exc}. Deterministic metrics and report are still available."}


def write_report(state: QuantResearchState) -> dict:
    c, comparison = state["config"], state["comparison"]
    s, b = comparison["strategy"], comparison["benchmark"]
    parameters = (
        f"Momentum lookback: {c['lookback']} sessions, skip: {c['skip_recent']} sessions"
        if c["strategy"] == "momentum" else "RSI period 14, oversold threshold 30"
    )
    report = f"""# QuantPilot AI — Research Report

## Research question
{state.get('query', 'Cross-sectional momentum research')}

## Methodology
{c['strategy_note']}
Data source: {c['data_source']}. Universe: {', '.join(c['tickers'])}. Benchmark: {c['benchmark']}.
Observed period: {state['backtest'].index.min():%Y-%m-%d} to {state['backtest'].index.max():%Y-%m-%d}.
Parameters: {parameters}. Top-N: {c['top_n']}.
Trading costs: {c['fee_bps']} bps fees and {c['slippage_bps']} bps slippage per unit turnover.
Aligned observations: {comparison['observations']}.

## Results
| Metric | Strategy | Benchmark |
|---|---:|---:|
| Total return | {s['total_return']:.2%} | {b['total_return']:.2%} |
| CAGR | {s['cagr']:.2%} | {b['cagr']:.2%} |
| Sharpe | {s['sharpe']:.3f} | {b['sharpe']:.3f} |
| Maximum drawdown | {s['max_drawdown']:.2%} | {b['max_drawdown']:.2%} |
| Volatility | {s['volatility']:.2%} | {b['volatility']:.2%} |

## AI research commentary
{state.get('ai_analysis', 'No AI commentary generated.')}

## Limitations
This is a historical simulation, not a forecast or investment recommendation. ETF history is not point-in-time constituent data. Results are sensitive to data revisions, corporate actions, missing observations, selection bias, liquidity, market impact, taxes and simplified transaction costs. No live trading is performed.
"""
    if c["data_source"] == "demo":
        report = "> **Synthetic data / 模拟数据** — No actual market prices. 标的名称仅为标签。\n\n" + report.replace("This is a historical simulation", "This is a synthetic simulation")
    return {"report": report}


def build_quant_graph():
    graph = StateGraph(QuantResearchState)
    graph.add_node("planner", plan_research)
    graph.add_node("data", fetch_data)
    graph.add_node("backtest", build_and_backtest)
    graph.add_node("risk", evaluate_risk)
    graph.add_node("local_llm", analyze_with_local_llm)
    graph.add_node("report", write_report)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "data")
    graph.add_edge("data", "backtest")
    graph.add_edge("backtest", "risk")
    graph.add_edge("risk", "local_llm")
    graph.add_edge("local_llm", "report")
    graph.add_edge("report", END)
    return graph.compile()


def run_quant_agent(query: str, config: dict | None = None) -> dict:
    return build_quant_graph().invoke({"query": query, "config": config or {}})
