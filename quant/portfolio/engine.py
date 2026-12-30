from __future__ import annotations
import pandas as pd

def run_portfolio_backtest(
    prices: pd.DataFrame,
    target_weights: pd.DataFrame,
    fee_bps: float = 5.0,
    slippage_bps: float = 5.0,
    periods: int = 252,
) -> pd.DataFrame:
    """Long-only portfolio backtest; close-derived weights take effect next bar."""
    if fee_bps < 0 or slippage_bps < 0:
        raise ValueError("Trading costs cannot be negative")
    if prices.empty or target_weights.empty:
        raise ValueError("Prices and target weights must not be empty")
    prices = prices.sort_index().astype(float)
    weights = target_weights.reindex(index=prices.index, columns=prices.columns).fillna(0.0)
    if (weights < 0).any().any():
        raise ValueError("Negative weights are not supported by this long-only engine")
    row_sums = weights.sum(axis=1)
    if (row_sums > 1.000001).any():
        raise ValueError("Target weights must sum to at most 1 per date")
    asset_returns = prices.pct_change().replace([float("inf"), -float("inf")], 0).fillna(0)
    held_weights = weights.shift(1).fillna(0)
    # Turnover is charged when the lagged target weights become holdings.
    # No position is held on the first price observation, so first-day turnover is zero.
    turnover = held_weights.diff().abs().sum(axis=1)
    turnover.iloc[0] = 0.0
    cost_rate = (fee_bps + slippage_bps) / 10000.0
    gross = (held_weights * asset_returns).sum(axis=1)
    net = gross - turnover * cost_rate
    equity = (1.0 + net).cumprod()
    return pd.DataFrame({
        "gross_return": gross,
        "turnover": turnover,
        "transaction_cost": turnover * cost_rate,
        "portfolio_return": net,
        "equity": equity,
    }, index=prices.index)

def equal_weight_top_n(scores: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    """Convert cross-sectional scores (index=date, columns=tickers) to long-only weights."""
    if top_n <= 0:
        raise ValueError("top_n must be positive")
    weights = pd.DataFrame(0.0, index=scores.index, columns=scores.columns)
    for date, row in scores.iterrows():
        eligible = row.dropna().nlargest(top_n)
        eligible = eligible[eligible > 0]
        if not eligible.empty:
            weights.loc[date, eligible.index] = 1.0 / len(eligible)
    return weights
