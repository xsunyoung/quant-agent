from dataclasses import dataclass
from quant.data.loader import load_market_data
from quant.strategies.cross_sectional import momentum_scores
from quant.portfolio.engine import equal_weight_top_n, run_portfolio_backtest
from quant.backtesting.benchmark import compare_to_benchmark

@dataclass
class ResearchConfig:
    tickers: list[str]
    benchmark: str = "SPY"
    start: str = "2018-01-01"
    end: str = "2025-01-01"
    lookback: int = 126
    skip_recent: int = 21
    top_n: int = 3
    fee_bps: float = 5.0
    slippage_bps: float = 5.0

def run_research(config: ResearchConfig) -> dict:
    requested = config.tickers if config.benchmark in config.tickers else config.tickers + [config.benchmark]
    raw = load_market_data(requested, config.start, config.end)
    close = raw.pivot(index="date", columns="ticker", values="close").sort_index()
    if config.benchmark not in close:
        raise ValueError(f"Benchmark {config.benchmark} missing from data")
    assets = [t for t in config.tickers if t != config.benchmark and t in close]
    prices = close[assets].dropna(how="all").ffill()
    scores = momentum_scores(prices, config.lookback, config.skip_recent)
    weights = equal_weight_top_n(scores, config.top_n)
    backtest = run_portfolio_backtest(prices, weights, config.fee_bps, config.slippage_bps)
    benchmark_returns = close[config.benchmark].pct_change().reindex(backtest.index).fillna(0)
    comparison = compare_to_benchmark(backtest.portfolio_return, benchmark_returns)
    return {"prices": prices, "scores": scores, "weights": weights, "backtest": backtest, "comparison": comparison}
