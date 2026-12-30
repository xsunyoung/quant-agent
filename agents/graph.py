from __future__ import annotations
from datetime import date
import pandas as pd
from langgraph.graph import StateGraph, START, END

from agents.state import QuantResearchState
from quant.data.loader import load_market_data
from quant.strategies.cross_sectional import momentum_scores
from quant.portfolio.engine import equal_weight_top_n, run_portfolio_backtest
from quant.backtesting.benchmark import compare_to_benchmark

def plan_research(state: QuantResearchState) -> dict:
    config = dict(state.get("config") or {})
    query = state.get("query", "")
    # Safe, deterministic defaults; user-provided structured config takes precedence.
    config.setdefault("tickers", ["QQQ", "IWM", "DIA", "XLK", "XLF"])
    config.setdefault("benchmark", "SPY")
    config.setdefault("start", "2018-01-01")
    config.setdefault("end", date.today().isoformat())
    config.setdefault("lookback", 126)
    config.setdefault("skip_recent", 21)
    config.setdefault("top_n", 3)
    config.setdefault("fee_bps", 5.0)
    config.setdefault("slippage_bps", 5.0)
    if "mean reversion" in query.lower() or "均值回归" in query:
        config["strategy_note"] = "The current MVP executes cross-sectional momentum only; mean-reversion execution is not enabled."
    else:
        config["strategy_note"] = "Long-only cross-sectional momentum, equal-weight top-N."
    return {"config": config, "errors": []}

def fetch_data(state: QuantResearchState) -> dict:
    c = state["config"]
    tickers = list(dict.fromkeys(c["tickers"] + [c["benchmark"]]))
    raw = load_market_data(tickers, c["start"], c["end"])
    close = raw.pivot(index="date", columns="ticker", values="close").sort_index()
    if c["benchmark"] not in close:
        raise ValueError(f"Benchmark {c['benchmark']} unavailable")
    assets = [t for t in c["tickers"] if t != c["benchmark"] and t in close.columns]
    if not assets:
        raise ValueError("No investable assets returned by data provider")
    prices = close[assets].dropna(how="all").ffill()
    return {"market_data": raw, "prices": prices, "benchmark_prices": close[c["benchmark"]]}

def build_and_backtest(state: QuantResearchState) -> dict:
    c = state["config"]
    prices = state["prices"]
    scores = momentum_scores(prices, c["lookback"], c["skip_recent"])
    weights = equal_weight_top_n(scores, c["top_n"])
    result = run_portfolio_backtest(prices, weights, c["fee_bps"], c["slippage_bps"])
    return {"scores": scores, "weights": weights, "backtest": result}

def evaluate_risk(state: QuantResearchState) -> dict:
    c = state["config"]
    benchmark_returns = state["benchmark_prices"].pct_change().reindex(state["backtest"].index).fillna(0)
    comparison = compare_to_benchmark(state["backtest"]["portfolio_return"], benchmark_returns)
    return {"comparison": comparison}

def write_report(state: QuantResearchState) -> dict:
    c = state["config"]
    s = state["comparison"]["strategy"]
    b = state["comparison"]["benchmark"]
    report = f"""# QuantPilot AI — Research Report

## Research question
{state.get('query', 'Cross-sectional momentum research')}

## Methodology
{c['strategy_note']}
Universe: {', '.join(c['tickers'])}. Benchmark: {c['benchmark']}.
Period: {c['start']} to {c['end']}. Momentum lookback: {c['lookback']} sessions; skip: {c['skip_recent']} sessions; top-N: {c['top_n']}.
Trading cost assumptions: {c['fee_bps']} bps fees and {c['slippage_bps']} bps slippage per unit turnover.

## Results
| Metric | Strategy | Benchmark |
|---|---:|---:|
| Total return | {s['total_return']:.2%} | {b['total_return']:.2%} |
| CAGR | {s['cagr']:.2%} | {b['cagr']:.2%} |
| Sharpe | {s['sharpe']:.3f} | {b['sharpe']:.3f} |
| Maximum drawdown | {s['max_drawdown']:.2%} | {b['max_drawdown']:.2%} |
| Volatility | {s['volatility']:.2%} | {b['volatility']:.2%} |

## Limitations
This is a historical simulation, not a forecast or investment recommendation. The MVP uses ETF history rather than point-in-time constituent data. Results remain sensitive to data revisions, corporate actions, missing observations, selection bias, liquidity, market impact and simplified transaction costs. No live trading is performed.
"""
    return {"report": report}

def build_quant_graph():
    graph = StateGraph(QuantResearchState)
    graph.add_node("planner", plan_research)
    graph.add_node("data", fetch_data)
    graph.add_node("backtest", build_and_backtest)
    graph.add_node("risk", evaluate_risk)
    graph.add_node("report", write_report)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "data")
    graph.add_edge("data", "backtest")
    graph.add_edge("backtest", "risk")
    graph.add_edge("risk", "report")
    graph.add_edge("report", END)
    return graph.compile()

def run_quant_agent(query: str, config: dict | None = None) -> dict:
    return build_quant_graph().invoke({"query": query, "config": config or {}})
