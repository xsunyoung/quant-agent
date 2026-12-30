import json
import pandas as pd
import pytest

from quant.data.loader import _normalise_frame, load_market_data


def test_normalise_yfinance_ohlcv_frame():
    dates = pd.date_range("2024-01-01", periods=2, freq="B")
    raw = pd.DataFrame(
        {"Open": [10, 11], "High": [11, 12], "Low": [9, 10],
         "Close": [10.5, 11.5], "Volume": [100, 120]},
        index=dates,
    )
    result = _normalise_frame(raw, "ABC")
    assert list(result.columns) == ["date", "ticker", "open", "high", "low", "close", "volume"]
    assert result["ticker"].unique().tolist() == ["ABC"]
    assert result["close"].tolist() == [10.5, 11.5]


def test_normalise_akshare_chinese_columns():
    raw = pd.DataFrame({
        "日期": ["2024-01-02"], "开盘": ["10"], "收盘": ["11"],
        "最高": ["12"], "最低": ["9"], "成交量": ["1000"],
    })
    result = _normalise_frame(raw, "600000")
    assert result.iloc[0]["ticker"] == "600000"
    assert result.iloc[0]["close"] == 11


def test_loader_rejects_unknown_provider():
    with pytest.raises(ValueError, match="Unsupported data source"):
        load_market_data(["SPY"], "2024-01-01", "2024-02-01", source="unknown")


def test_loader_rejects_empty_universe():
    with pytest.raises(ValueError, match="At least one ticker"):
        load_market_data([], "2024-01-01", "2024-02-01")
