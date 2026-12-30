import numpy as np
import pandas as pd

def calculate_metrics(returns: pd.Series, periods: int = 252) -> dict:
    r = returns.dropna().astype(float)
    if r.empty:
        return {"total_return": 0.0, "cagr": 0.0, "sharpe": 0.0, "max_drawdown": 0.0, "volatility": 0.0}
    equity = (1 + r).cumprod()
    years = len(r) / periods
    cagr = float(equity.iloc[-1] ** (1 / years) - 1) if years > 0 and equity.iloc[-1] > 0 else 0.0
    vol = float(r.std(ddof=1) * np.sqrt(periods)) if len(r) > 1 else 0.0
    sharpe = float(r.mean() / r.std(ddof=1) * np.sqrt(periods)) if len(r) > 1 and r.std(ddof=1) > 0 else 0.0
    dd = equity / equity.cummax() - 1
    return {"total_return": float(equity.iloc[-1] - 1), "cagr": cagr,
            "sharpe": sharpe, "max_drawdown": float(dd.min()), "volatility": vol}
