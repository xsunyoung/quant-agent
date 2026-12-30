# QuantPilot AI — Product V1

## Product promise
A reproducible research workspace for testing long-only US-equity ETF hypotheses with explicit assumptions, benchmark comparison and risk reporting.

## User journey
1. Choose universe, benchmark and date window.
2. Fetch and validate daily market data.
3. Compute lagged cross-sectional momentum scores.
4. Select top-N positive scores and assign equal weights.
5. Apply weights one session later and deduct turnover costs.
6. Review performance, risk, allocations and downloadable CSV artifacts.

## V1 acceptance
- Dashboard launches locally.
- User can configure tickers, dates, lookback, skip period, top-N and costs.
- Outputs include portfolio and benchmark curves, metrics, target weights and CSV.
- Data failures are surfaced, not silently treated as valid results.
- No arbitrary LLM-generated code is executed.

## Limitations
No live trading, point-in-time equity constituents, realistic market impact, taxes, shorting, intraday execution or production-grade data entitlement.
