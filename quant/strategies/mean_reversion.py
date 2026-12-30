from __future__ import annotations

import pandas as pd


def rsi_values(close: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """Calculate Wilder-style RSI using only current and prior closing prices."""
    if period <= 1:
        raise ValueError("RSI period must be greater than 1")

    def _one(series: pd.Series) -> pd.Series:
        delta = series.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
        rs = avg_gain / avg_loss.replace(0, float("nan"))
        rsi = 100 - (100 / (1 + rs))
        rsi = rsi.mask((avg_loss == 0) & (avg_gain > 0), 100.0)
        rsi = rsi.mask((avg_gain == 0) & (avg_loss > 0), 0.0)
        return rsi

    return close.apply(_one)


def mean_reversion_scores(
    close: pd.DataFrame, period: int = 14, oversold_threshold: float = 30.0
) -> pd.DataFrame:
    """Positive scores only for oversold assets; weights take effect on the next session."""
    if not 0 < oversold_threshold < 50:
        raise ValueError("oversold_threshold must be between 0 and 50")
    rsi = rsi_values(close, period)
    return (oversold_threshold - rsi).clip(lower=0)
