from __future__ import annotations
import pandas as pd

def rolling_time_splits(index: pd.Index, train_size: int, test_size: int, step: int | None = None):
    """Yield positional train/test slices without shuffling time-series observations."""
    if train_size <= 0 or test_size <= 0:
        raise ValueError("train_size and test_size must be positive")
    step = test_size if step is None else step
    if step <= 0:
        raise ValueError("step must be positive")
    start = 0
    while start + train_size + test_size <= len(index):
        train = index[start:start + train_size]
        test = index[start + train_size:start + train_size + test_size]
        yield train, test
        start += step

def evaluate_walk_forward(
    prices: pd.DataFrame,
    signal_builder,
    train_size: int,
    test_size: int,
    fee_bps: float = 5.0,
    slippage_bps: float = 5.0,
) -> pd.DataFrame:
    """Evaluate a signal builder on chronological OOS windows.

    signal_builder receives only the training price frame and must return a
    parameter/config object or callable. The callable receives the full price
    frame and returns a date-indexed target-weight frame. This interface keeps
    model fitting separate from OOS scoring.
    """
    from quant.portfolio.engine import run_portfolio_backtest
    results = []
    for fold, (train_idx, test_idx) in enumerate(
        rolling_time_splits(prices.index, train_size, test_size), start=1
    ):
        train = prices.loc[train_idx]
        test = prices.loc[test_idx]
        weight_builder = signal_builder(train)
        weights = weight_builder(prices.loc[:test.index[-1]])
        test_weights = weights.reindex(test.index).fillna(0)
        # The first OOS day's position is intentionally zero because no prior
        # holdings are carried across folds; this avoids hidden state leakage.
        test_result = run_portfolio_backtest(
            test, test_weights, fee_bps=fee_bps, slippage_bps=slippage_bps
        )
        results.append({
            "fold": fold,
            "train_start": train.index[0],
            "train_end": train.index[-1],
            "test_start": test.index[0],
            "test_end": test.index[-1],
            "observations": len(test_result),
            "total_return": float(test_result["equity"].iloc[-1] - 1),
        })
    return pd.DataFrame(results)
