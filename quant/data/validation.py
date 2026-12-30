import pandas as pd

REQUIRED = {"date", "ticker", "open", "high", "low", "close", "volume"}


def validate_ohlcv(df: pd.DataFrame) -> None:
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("Dataset is empty")
    numeric = ["open", "high", "low", "close", "volume"]
    if df[numeric].isna().any().any():
        raise ValueError("OHLCV contains missing numeric values")
    if (df[["open", "high", "low", "close"]] <= 0).any().any():
        raise ValueError("Prices must be positive")
    if (df["volume"] < 0).any():
        raise ValueError("Volume cannot be negative")
    if (df["high"] < df[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError("High must be at least as large as open, close and low")
    if (df["low"] > df[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError("Low must be no greater than open, close and high")
    if df.duplicated(["ticker", "date"]).any():
        raise ValueError("Duplicate ticker/date rows")
    for ticker, group in df.groupby("ticker"):
        if not pd.to_datetime(group["date"]).is_monotonic_increasing:
            raise ValueError(f"Dates are not sorted for {ticker}")
