from __future__ import annotations

import pandas as pd
import yfinance as yf
from quant.data.validation import validate_ohlcv

REQUIRED = {"open", "high", "low", "close", "volume"}


def _normalise_frame(df: pd.DataFrame, ticker: str) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    rename = {
        "Date": "date", "日期": "date", "Open": "open", "开盘": "open",
        "High": "high", "最高": "high", "Low": "low", "最低": "low",
        "Close": "close", "收盘": "close", "Volume": "volume", "成交量": "volume",
    }
    df = df.rename(columns=rename).reset_index()
    if "date" not in df.columns:
        candidates = [c for c in df.columns if str(c).lower() in {"date", "日期"}]
        if candidates:
            df = df.rename(columns={candidates[0]: "date"})
        elif "index" in df.columns and pd.api.types.is_datetime64_any_dtype(df["index"]):
            df = df.rename(columns={"index": "date"})
    missing = (REQUIRED | {"date"}) - set(df.columns)
    if missing:
        raise ValueError(f"{ticker}: provider response missing {sorted(missing)}")
    df["ticker"] = ticker
    for col in REQUIRED:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df[["date", "ticker", "open", "high", "low", "close", "volume"]].dropna(
        subset=["date", *REQUIRED]
    ).sort_values("date").reset_index(drop=True)


def _load_yfinance(tickers: list[str], start: str, end: str) -> list[pd.DataFrame]:
    frames = []
    for ticker in tickers:
        raw = yf.download(ticker, start=start, end=end, auto_adjust=True,
                          progress=False, group_by="column", threads=False)
        frame = _normalise_frame(raw, ticker)
        if not frame.empty:
            frames.append(frame)
    return frames


def _load_akshare(tickers: list[str], start: str, end: str) -> list[pd.DataFrame]:
    try:
        import akshare as ak
    except ImportError as exc:
        raise RuntimeError("AKShare is optional. Install with: pip install -e '.[china-data]'") from exc
    frames = []
    for ticker in tickers:
        raw = ak.stock_zh_a_hist(
            symbol=ticker, period="daily",
            start_date=pd.Timestamp(start).strftime("%Y%m%d"),
            end_date=pd.Timestamp(end).strftime("%Y%m%d"), adjust="qfq",
        )
        frame = _normalise_frame(raw, ticker)
        if not frame.empty:
            frames.append(frame)
    return frames


def load_market_data(tickers: list[str], start: str, end: str, source: str = "yfinance") -> pd.DataFrame:
    """Load daily OHLCV data into a stable schema; AKShare supports mainland China A-shares."""
    tickers = list(dict.fromkeys(str(t).strip().upper() for t in tickers if str(t).strip()))
    if not tickers:
        raise ValueError("At least one ticker is required")
    if pd.Timestamp(start) >= pd.Timestamp(end):
        raise ValueError("Start date must be earlier than end date")
    source = source.lower().strip()
    if source == "yfinance":
        frames = _load_yfinance(tickers, start, end)
    elif source == "demo":
        from quant.data.demo import demo_frames
        frames = demo_frames(tickers, start, end)
    elif source == "akshare":
        frames = _load_akshare(tickers, start, end)
    else:
        raise ValueError("Unsupported data source. Choose demo, yfinance or akshare.")
    if not frames:
        raise ValueError(f"No market data returned from {source}")
    out = pd.concat(frames, ignore_index=True).drop_duplicates(["ticker", "date"], keep="last")
    out = out.sort_values(["ticker", "date"]).reset_index(drop=True)
    validate_ohlcv(out)
    return out
