# V0.3 — Portfolio & Out-of-Sample Evaluation

## Delivered in this increment
- Long-only multi-asset portfolio backtest with lagged target weights.
- Turnover-based fee and slippage model.
- Cross-sectional momentum score and equal-weight top-N allocation.
- Strategy-versus-benchmark comparison and information ratio.
- Chronological rolling time split utility.
- Deterministic unit tests.

## Important limitations
- This is a research prototype, not a production execution system.
- Portfolio weights are long-only and gross exposure is capped at 100%.
- The first bar of each backtest has no prior position.
- The walk-forward helper is a framework scaffold; strategy/model fitting and parameter selection must be performed strictly on training windows. The OOS evaluation must not use test-window outcomes to select parameters.
- Corporate actions, survivorship bias, point-in-time universe membership, delisted securities, and realistic market impact require more complete data before drawing investment conclusions.
