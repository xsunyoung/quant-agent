"""Reproducible synthetic prices on a weekday calendar."""
from zlib import crc32

import numpy as np
import pandas as pd


def demo_frames(tickers: list[str], start: str, end: str) -> list[pd.DataFrame]:
    # Anchor paths so changing the visible window preserves overlapping prices.
    if pd.Timestamp(start) < pd.Timestamp("1990-01-01") or pd.Timestamp(end) > pd.Timestamp("2100-12-31"):
        raise ValueError("Demo dates must be within 1990–2100.")
    dates = pd.bdate_range("1990-01-01", end)
    visible = dates >= pd.Timestamp(start)
    if not visible.any():
        raise ValueError("Include at least one weekday.")
    market = np.random.default_rng(1729).normal(0.00015, 0.008, len(dates))
    frames = []
    for ticker in tickers:
        rng = np.random.default_rng(crc32(ticker.encode()))
        returns = market + rng.normal(0, 0.012, len(dates))
        close = 100 * np.exp(returns.cumsum())
        opening = np.r_[100.0, close[:-1]]
        frames.append(pd.DataFrame({
            "date": dates, "ticker": ticker, "open": opening,
            "high": np.maximum(opening, close) * 1.003,
            "low": np.minimum(opening, close) * 0.997,
            "close": close, "volume": 1_000_000,
        }).loc[visible])
    return frames
