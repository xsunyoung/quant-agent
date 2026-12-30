import numpy as np
import pandas as pd
import pytest
from quant.data.validation import validate_ohlcv
from quant.features.indicators import add_indicators
from quant.strategies.signals import sma_crossover
from quant.backtesting.engine import run_backtest
from quant.backtesting.metrics import calculate_metrics

def sample():
    dates = pd.date_range("2020-01-01", periods=100, freq="B")
    close = np.linspace(100, 150, len(dates))
    return pd.DataFrame({"date": dates, "ticker": "SPY", "open": close,
        "high": close + 1, "low": close - 1, "close": close, "volume": 1000})

def test_valid_data_and_indicators():
    df = sample()
    validate_ohlcv(df)
    result = add_indicators(df)
    assert "rsi_14" in result and "macd" in result
    assert result["sma_20"].notna().sum() > 0

def test_duplicate_rejected():
    df = sample()
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError):
        validate_ohlcv(df)

def test_backtest_shifts_signal_and_applies_cost():
    df = sample()
    signal = pd.Series(1.0, index=df.index)
    result = run_backtest(df, signal, fee_bps=10, slippage_bps=10)
    assert result.position.iloc[0] == 0
    assert result.strategy_return.iloc[1] < result.asset_return.iloc[1]

def test_metrics_are_finite():
    metrics = calculate_metrics(pd.Series([0.01, -0.005, 0.002]))
    assert all(np.isfinite(v) for v in metrics.values())


def test_ohlcv_rejects_inconsistent_high_low():
    df = sample()
    df.loc[0, "high"] = df.loc[0, "close"] - 1
    with pytest.raises(ValueError, match="High must"):
        validate_ohlcv(df)
