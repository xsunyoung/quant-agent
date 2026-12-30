# Dataset Plan

## Supported prototype sources

- **yfinance:** international symbols, including US-listed ETFs and equities. The adapter requests auto-adjusted daily bars.
- **AKShare (optional):** mainland China A-share daily history, using adjusted daily OHLCV. Install with `pip install -e ".[china-data]"`.

Use a benchmark from the same market, currency and provider as the investable universe. Do not mix A-share assets with a US ETF benchmark and interpret the result as a meaningful relative comparison.

## Required normalized fields

`date, ticker, open, high, low, close, volume`.

The adapter normalizes English/Chinese provider column names, parses dates and numeric values, removes incomplete rows and duplicate ticker/date keys. The validation module additionally checks positive prices, non-negative volume and monotonic dates.

## Production requirements

Prototype providers are subject to availability, terms and usage restrictions. For production or public distribution, use a licensed provider and preserve source, retrieval timestamp, point-in-time corporate-action adjustments, trading calendars and universe metadata.

Avoid survivorship bias by using point-in-time constituents for historical single-stock universes. ETF prototype results do not eliminate selection or benchmark biases.
