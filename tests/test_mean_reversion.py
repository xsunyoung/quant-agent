import numpy as np
import pandas as pd
import pytest

from quant.strategies.mean_reversion import mean_reversion_scores, rsi_values


def test_rsi_mean_reversion_scores_oversold_assets():
    dates = pd.date_range("2024-01-01", periods=40, freq="B")
    prices = pd.DataFrame({"DOWN": np.linspace(100, 60, 40), "UP": np.linspace(60, 100, 40)}, index=dates)
    rsi = rsi_values(prices, period=14)
    scores = mean_reversion_scores(prices, period=14, oversold_threshold=30)
    assert rsi.loc[dates[-1], "DOWN"] < 30
    assert scores.loc[dates[-1], "DOWN"] > 0
    assert scores.loc[dates[-1], "UP"] == 0


def test_mean_reversion_validates_threshold():
    with pytest.raises(ValueError):
        mean_reversion_scores(pd.DataFrame({"A": [1, 2, 3]}), oversold_threshold=50)
