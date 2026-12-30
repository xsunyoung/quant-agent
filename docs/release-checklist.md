# QuantPilot AI Release Checklist

## Product
- [x] Bilingual English / Simplified Chinese dashboard.
- [x] Historical daily data ingestion (prototype provider).
- [x] Cross-sectional momentum portfolio.
- [x] Lagged holdings and turnover cost accounting.
- [x] Benchmark comparison and risk metrics.
- [x] LangGraph deterministic research workflow.
- [x] Markdown report generation.
- [x] CSV downloads.
- [x] Docker launch configuration.

## Verification still required before public V1.0
- [ ] Latest GitHub Actions run green.
- [ ] Browser QA on desktop and mobile.
- [ ] Successful live market-data request in deployment environment.
- [ ] Streamlit Cloud or container hosting deployment.
- [ ] Full end-to-end test using a fixed reproducible date range.
- [ ] Review data licensing and provider terms for intended use.

## Known scope limitations
The current Planner is deterministic, not an LLM-powered autonomous reasoning agent. The product currently executes cross-sectional momentum only. No live trading, brokerage connection, point-in-time constituent history, realistic market impact or investment recommendations are provided.
