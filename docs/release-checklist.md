# QuantPilot AI Release Checklist

## Implemented in repository
- [x] Bilingual English / Simplified Chinese dashboard.
- [x] Daily OHLCV ingestion via yfinance.
- [x] Optional AKShare provider for mainland China A-shares.
- [x] OHLCV normalization and validation.
- [x] Cross-sectional momentum and equal-weight top-N portfolio.
- [x] Lagged holdings and turnover-based cost accounting.
- [x] Benchmark comparison and risk metrics.
- [x] LangGraph workflow with deterministic plan and orchestration.
- [x] Optional local Ollama commentary with graceful fallback.
- [x] Markdown research report and CSV downloads.
- [x] Docker image and optional Ollama Compose profile.
- [x] Unit tests and GitHub Actions CI.

## Required before calling it production-ready
- [ ] Latest CI run green on the latest commit.
- [ ] Install and verify AKShare against current A-share provider responses.
- [ ] End-to-end run against a fixed, versioned market-data fixture.
- [ ] Browser QA on desktop and mobile.
- [ ] Deploy to a hosting account and verify public/private access.
- [ ] Configure authentication, HTTPS, monitoring and resource limits for public use.
- [ ] Review data-provider licensing and commercial usage rights.
- [ ] Security review of any remote Ollama endpoint.

## Known scope limitations
This is a research MVP, not an execution platform. No futures contract specifications, margin model, order routing, brokerage connection, live trading, point-in-time constituent data or guaranteed real-time feed is included. The LLM comments on supplied metrics; it does not independently verify market facts. Historical simulations are not forecasts or investment recommendations.
