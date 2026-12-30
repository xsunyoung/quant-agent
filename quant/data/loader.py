from __future__ import annotations
import pandas as pd
import yfinance as yf

REQUIRED = {"Open", "High", "Low", "Close", "Volume"}

def load_market_data(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    frames = []
    for ticker in tickers:
        df = yf.download(ticker, start=start, end=end, auto_adjust=True,
                         progress=False, group_by="column")
        if df.empty:
            continue
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        missing = REQUIRED - set(df.columns)
        if missing:
            raise ValueError(f"{ticker}: missing columns {sorted(missing)}")
        df = df.reset_index()
        df["ticker"] = ticker
        frames.append(df[["Date", "ticker", "Open", "High", "Low", "Close", "Volume"]])
    if not frames:
        raise ValueError("No market data returned")
    out = pd.concat(frames, ignore_index=True)
    out = out.rename(columns={"Date": "date", "Open": "open", "High": "high",
                              "Low": "low", "Close": "close", "Volume": "volume"})
    return out.sort_values(["ticker", "date"]).reset_index(drop=True)
