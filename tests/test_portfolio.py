import numpy as np
import pandas as pd
import pytest
from quant.portfolio.engine import run_portfolio_backtest, equal_weight_top_n
from quant.strategies.cross_sectional import momentum_scores
from quant.backtesting.benchmark import compare_to_benchmark
from quant.evaluation.walk_forward import rolling_time_splits

def test_portfolio_weights_are_lagged_and_costed():
    idx = pd.date_range("2024-01-01", periods=4, freq="B")
    prices = pd.DataFrame({"AAA":[100,110,121,133.1], "BBB":[100,100,100,100]}, index=idx)
    weights = pd.DataFrame({"AAA":[1,1,1,1], "BBB":[0,0,0,0]}, index=idx)
    result = run_portfolio_backtest(prices, weights, fee_bps=10, slippage_bps=10)
    assert result["portfolio_return"].iloc[0] == 0
    assert result["portfolio_return"].iloc[1] > 0
    assert result["transaction_cost"].iloc[0] == 0
    assert result["transaction_cost"].iloc[1] > 0

def test_rejects_overallocated_weights():
    idx = pd.date_range("2024-01-01", periods=2, freq="B")
    prices = pd.DataFrame({"AAA":[10,11], "BBB":[10,11]}, index=idx)
    weights = pd.DataFrame({"AAA":[0.8,0.8], "BBB":[0.8,0.8]}, index=idx)
    with pytest.raises(ValueError):
        run_portfolio_backtest(prices, weights)

def test_top_n_equal_weights():
    scores = pd.DataFrame({"A":[0.9], "B":[0.5], "C":[-0.1]})
    weights = equal_weight_top_n(scores, top_n=2)
    assert weights.iloc[0].to_dict() == {"A":0.5,"B":0.5,"C":0.0}

def test_momentum_score_uses_lagged_prices():
    close = pd.DataFrame({"A":range(100, 150)})
    scores = momentum_scores(close, lookback=20, skip_recent=5)
    assert pd.isna(scores.iloc[19,0])
    assert scores.iloc[20,0] > 0

def test_benchmark_comparison():
    r = pd.Series([0.01,0.0,-0.01])
    result = compare_to_benchmark(r, r * 0.5)
    assert result["observations"] == 3
    assert np.isfinite(result["information_ratio"])

def test_walk_forward_splits_are_chronological():
    idx = pd.date_range("2020-01-01", periods=30, freq="B")
    splits = list(rolling_time_splits(idx, train_size=10, test_size=5))
    assert len(splits) == 4
    assert splits[0][0][-1] < splits[0][1][0]
