import pandas as pd

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    out = df.sort_values(["ticker", "date"]).copy()
    groups = out.groupby("ticker", group_keys=False)
    out["return_1d"] = groups["close"].pct_change()
    out["return_5d"] = groups["close"].pct_change(5)
    out["return_20d"] = groups["close"].pct_change(20)
    out["sma_20"] = groups["close"].transform(lambda s: s.rolling(20).mean())
    out["sma_50"] = groups["close"].transform(lambda s: s.rolling(50).mean())
    delta = groups["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.groupby(out["ticker"]).transform(lambda s: s.ewm(alpha=1/14, min_periods=14, adjust=False).mean())
    avg_loss = loss.groupby(out["ticker"]).transform(lambda s: s.ewm(alpha=1/14, min_periods=14, adjust=False).mean())
    rs = avg_gain / avg_loss.replace(0, float("nan"))
    out["rsi_14"] = 100 - (100 / (1 + rs))
    ema12 = groups["close"].transform(lambda s: s.ewm(span=12, adjust=False).mean())
    ema26 = groups["close"].transform(lambda s: s.ewm(span=26, adjust=False).mean())
    out["macd"] = ema12 - ema26
    out["macd_signal"] = out.groupby("ticker")["macd"].transform(lambda s: s.ewm(span=9, adjust=False).mean())
    out["volatility_20d"] = groups["return_1d"].transform(lambda s: s.rolling(20).std() * (252 ** 0.5))
    out["momentum_126d"] = groups["close"].pct_change(126)
    return out
