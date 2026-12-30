import pandas as pd
from quant.backtesting.metrics import calculate_metrics

def compare_to_benchmark(strategy_returns: pd.Series, benchmark_returns: pd.Series) -> dict:
    aligned = pd.concat(
        [strategy_returns.rename("strategy"), benchmark_returns.rename("benchmark")],
        axis=1,
    ).dropna()
    if aligned.empty:
        raise ValueError("Strategy and benchmark have no overlapping observations")
    active = aligned["strategy"] - aligned["benchmark"]
    return {
        "strategy": calculate_metrics(aligned["strategy"]),
        "benchmark": calculate_metrics(aligned["benchmark"]),
        "active_return_mean": float(active.mean()),
        "tracking_error": float(active.std(ddof=1) * (252 ** 0.5)) if len(active) > 1 else 0.0,
        "information_ratio": float(active.mean() / active.std(ddof=1) * (252 ** 0.5))
            if len(active) > 1 and active.std(ddof=1) > 0 else 0.0,
        "observations": int(len(aligned)),
    }
