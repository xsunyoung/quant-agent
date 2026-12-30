from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import streamlit as st
import plotly.express as px
from quant.data.loader import load_market_data
from quant.strategies.cross_sectional import momentum_scores
from quant.portfolio.engine import equal_weight_top_n, run_portfolio_backtest
from quant.backtesting.benchmark import compare_to_benchmark

st.set_page_config(page_title="QuantPilot AI", page_icon="📈", layout="wide")
st.title("QuantPilot AI")
st.caption("AI-assisted quantitative research workspace · US equities · Research-only prototype")
with st.sidebar:
    st.header("Research configuration")
    tickers_text = st.text_input("Universe (comma-separated)", "SPY, QQQ, IWM, DIA, XLK, XLF")
    tickers = list(dict.fromkeys(x.strip().upper() for x in tickers_text.split(",") if x.strip()))
    benchmark = st.text_input("Benchmark", "SPY").strip().upper()
    start = st.date_input("Start date", value=pd.Timestamp("2018-01-01"))
    end = st.date_input("End date", value=pd.Timestamp.today().date())
    lookback = st.slider("Momentum lookback (sessions)", 40, 252, 126)
    skip_recent = st.slider("Skip most recent sessions", 0, 40, 21)
    top_n = st.slider("Holdings", 1, max(1, len(tickers)), min(3, max(1, len(tickers))))
    fee = st.number_input("Fee (bps per turnover)", min_value=0.0, value=5.0, step=1.0)
    slippage = st.number_input("Slippage (bps per turnover)", min_value=0.0, value=5.0, step=1.0)
    run = st.button("Run research", type="primary", use_container_width=True)

st.info("Signals use historical prices and target weights take effect with a one-session lag. Results are hypothetical.")
if run:
    if not tickers or start >= end:
        st.error("Enter valid tickers and a start date earlier than the end date.")
        st.stop()
    requested = tickers if benchmark in tickers else tickers + [benchmark]
    with st.spinner("Downloading data and running research..."):
        try:
            raw = load_market_data(requested, str(start), str(end + pd.Timedelta(days=1)))
            close = raw.pivot(index="date", columns="ticker", values="close").sort_index()
            if benchmark not in close:
                raise ValueError(f"Benchmark {benchmark} is unavailable.")
            assets = [t for t in tickers if t != benchmark and t in close.columns]
            if not assets:
                raise ValueError("Add at least one investable asset other than the benchmark.")
            prices = close[assets].dropna(how="all").ffill()
            scores = momentum_scores(prices, lookback, skip_recent)
            weights = equal_weight_top_n(scores, top_n)
            result = run_portfolio_backtest(prices, weights, fee, slippage)
            bench = close[benchmark].pct_change().reindex(result.index).fillna(0)
            comparison = compare_to_benchmark(result.portfolio_return, bench)
        except Exception as exc:
            st.exception(exc)
            st.stop()
    m = comparison["strategy"]
    bm = comparison["benchmark"]
    cols = st.columns(5)
    cols[0].metric("Portfolio return", f"{m['total_return']:.1%}")
    cols[1].metric("CAGR", f"{m['cagr']:.1%}")
    cols[2].metric("Sharpe", f"{m['sharpe']:.2f}")
    cols[3].metric("Max drawdown", f"{m['max_drawdown']:.1%}")
    cols[4].metric("Volatility", f"{m['volatility']:.1%}")
    equity = pd.DataFrame({"QuantPilot": result.equity, benchmark: (1 + bench).cumprod()})
    st.plotly_chart(px.line(equity, title="Growth of $1 (hypothetical)"), use_container_width=True)
    left, right = st.columns(2)
    with left:
        st.subheader("Benchmark comparison")
        st.dataframe(pd.DataFrame([m, bm], index=["QuantPilot", benchmark]).style.format("{:.3f}"), use_container_width=True)
    with right:
        st.subheader("Latest target allocation")
        alloc = weights.iloc[-1]
        alloc = alloc[alloc > 0].sort_values(ascending=False)
        if not alloc.empty:
            st.plotly_chart(px.pie(values=alloc.values, names=alloc.index), use_container_width=True)
        else:
            st.warning("No positive momentum candidates on the latest date.")
    st.subheader("Backtest diagnostics")
    st.dataframe(result.tail(20), use_container_width=True)
    st.download_button("Download backtest CSV", result.to_csv().encode(), "quantpilot_backtest.csv", "text/csv")
    st.download_button("Download target weights", weights.to_csv().encode(), "quantpilot_weights.csv", "text/csv")
else:
    st.markdown("### Start a research experiment\nChoose an ETF universe, benchmark, date range, momentum parameters and trading costs in the sidebar, then run the experiment. The dashboard reports performance, risk, allocation and downloadable CSV outputs.")
    st.markdown("**Current strategy:** long-only cross-sectional momentum with equal-weight top-N allocation. No live trading or investment advice.")
