from __future__ import annotations
import pandas as pd

def run_backtest(df: pd.DataFrame, signal: pd.Series, fee_bps: float = 5,
                 slippage_bps: float = 5) -> pd.DataFrame:
    if not df.index.equals(signal.index):
        signal = signal.reindex(df.index)
    if fee_bps < 0 or slippage_bps < 0:
        raise ValueError("Costs cannot be negative")
    out = df.copy()
    # Shift positions one bar: today's close-derived signal applies to next bar.
    out["position"] = signal.fillna(0).clip(0, 1).shift(1).fillna(0)
    out["asset_return"] = out["close"].pct_change().fillna(0)
    out["turnover"] = out["position"].diff().abs().fillna(out["position"].abs())
    cost = (fee_bps + slippage_bps) / 10000
    out["strategy_return"] = out["position"] * out["asset_return"] - out["turnover"] * cost
    out["equity"] = (1 + out["strategy_return"]).cumprod()
    return out
