import pandas as pd

def momentum_scores(close: pd.DataFrame, lookback: int = 126, skip_recent: int = 21) -> pd.DataFrame:
    """Cross-sectional momentum score; excludes the most recent skip_recent sessions."""
    if lookback <= 0 or skip_recent < 0 or skip_recent >= lookback:
        raise ValueError("Require lookback > skip_recent >= 0")
    return close.shift(skip_recent).div(close.shift(lookback)) - 1.0
