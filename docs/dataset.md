# Dataset Plan

Initial universe: liquid US ETFs (SPY, QQQ, IWM, DIA, XLK, XLF, XLE, XLV). Daily bars are sufficient for the MVP.

Required fields: date, ticker, open, high, low, close, adjusted close (or consistently adjusted OHLC), volume, source, retrieved_at.

Prototype source: yfinance, subject to provider availability, terms, and usage restrictions. For production or public distribution, use a licensed provider and preserve point-in-time corporate-action and universe metadata.

Quality checks: schema, duplicate ticker/date keys, monotonic dates, positive prices, non-negative volume, missing sessions, stale observations, and adjustment consistency.

Avoid survivorship bias by using point-in-time constituents for historical single-stock universes. ETF prototype results do not eliminate all selection or benchmark biases.
