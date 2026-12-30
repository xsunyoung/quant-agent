import pandas as pd

def sma_crossover(df: pd.DataFrame, fast: int = 20, slow: int = 50) -> pd.Series:
    if fast <= 0 or slow <= fast:
        raise ValueError("Require 0 < fast < slow")
    return (df["close"].rolling(fast).mean() > df["close"].rolling(slow).mean()).astype(float)

def momentum_signal(df: pd.DataFrame, lookback: int = 126) -> pd.Series:
    if lookback <= 0:
        raise ValueError("lookback must be positive")
    return (df["close"].pct_change(lookback) > 0).astype(float)
