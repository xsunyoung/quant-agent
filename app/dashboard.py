from __future__ import annotations
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import streamlit as st
import plotly.express as px

from quant.data.loader import load_market_data
from quant.strategies.cross_sectional import momentum_scores
from quant.strategies.mean_reversion import mean_reversion_scores
from quant.portfolio.engine import equal_weight_top_n, run_portfolio_backtest
from quant.backtesting.benchmark import compare_to_benchmark

st.set_page_config(page_title="QuantPilot AI", page_icon="📈", layout="wide")

# Keep the language selector in the top-right corner of the application header.
header_left, header_right = st.columns([8, 2])
with header_right:
    language = st.selectbox(
        "Language / 语言",
        options=["English", "简体中文"],
        index=0,
        key="qp_language",
        label_visibility="collapsed",
    )

ZH = language == "简体中文"

def tr(en: str, zh: str) -> str:
    return zh if ZH else en

with header_left:
    st.title("QuantPilot AI")
    st.caption(tr(
        "AI-powered quantitative research workspace · Research prototype",
        "AI 驱动的量化研究平台 · 研究原型"
    ))

with st.sidebar:
    st.header(tr("Research configuration", "研究参数"))
    tickers_text = st.text_input(
        tr("Universe (comma-separated)", "股票池（逗号分隔）"),
        "SPY, QQQ, IWM, DIA, XLK, XLF",
        help=tr("Enter ticker symbols such as SPY, QQQ and IWM.", "输入股票代码，例如 SPY、QQQ 和 IWM。")
    )
    tickers = list(dict.fromkeys(x.strip().upper() for x in tickers_text.split(",") if x.strip()))
    benchmark = st.text_input(tr("Benchmark", "基准指数"), "SPY").strip().upper()
    strategy_choice = st.selectbox(
        tr("Strategy", "策略"),
        options=["auto", "momentum", "mean_reversion"],
        format_func=lambda value: tr("AI choose from question", "由 AI 根据问题选择") if value == "auto" else (tr("Cross-sectional momentum", "横截面动量") if value == "momentum" else tr("RSI mean reversion", "RSI 均值回归")),
    )
    strategy = "momentum" if strategy_choice == "auto" else strategy_choice
    data_source = st.selectbox(
        tr("Market data provider", "行情数据源"),
        options=["yfinance", "akshare", "demo"],
        format_func=lambda x: tr("Offline demo (synthetic)", "离线演示（模拟数据）") if x == "demo" else x,
        help=tr("yfinance: international tickers; AKShare: mainland China A-shares.", "yfinance：国际市场代码；AKShare：中国 A 股代码。")
    )
    if data_source == "demo":
        st.warning(tr("Synthetic weekday prices. Symbols are labels only.", "模拟工作日价格，股票代码仅为标签。"))
        st.caption(tr("Leave Ollama off for a fully offline run.", "关闭 Ollama 即可完全离线运行。"))
    start = st.date_input(tr("Start date", "开始日期"), value=pd.Timestamp("2018-01-01"))
    end = st.date_input(tr("End date", "结束日期"), value=pd.Timestamp.today().date())
    lookback = st.slider(tr("Momentum lookback (sessions)", "动量回看周期（交易日）"), 40, 252, 126)
    skip_recent = st.slider(tr("Skip most recent sessions", "跳过最近交易日"), 0, 40, 21)
    top_n = st.slider(tr("Number of holdings", "持仓数量"), 1, max(1, len(tickers)), min(3, max(1, len(tickers))))
    fee = st.number_input(tr("Fee (bps per turnover)", "交易手续费（每单位换手，基点）"), min_value=0.0, value=5.0, step=1.0)
    slippage = st.number_input(tr("Slippage (bps per turnover)", "滑点（每单位换手，基点）"), min_value=0.0, value=5.0, step=1.0)
    st.divider()
    st.subheader(tr("Local AI (optional)", "本地 AI（可选）"))
    ollama_enabled = st.toggle(tr("Enable local Ollama planner and analysis", "启用本地 Ollama 研究规划与分析"), value=False)
    ollama_model = st.text_input(tr("Ollama model", "Ollama 模型"), "qwen2.5:7b", disabled=not ollama_enabled)
    ollama_base_url = st.text_input(tr("Ollama URL", "Ollama 地址"), os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"), disabled=not ollama_enabled)
    run = st.button(tr("Run research", "运行量化研究"), type="primary", use_container_width=True)

st.info(tr(
    "Signals use historical prices and target weights take effect with a one-session lag. Results are hypothetical, not investment advice.",
    "策略信号仅使用历史价格，目标权重延后一交易日生效。回测结果为模拟结果，不构成投资建议。"
))

with st.expander(tr("AI Quant Research Agent", "AI 量化研究 Agent"), expanded=True):
    agent_query = st.text_area(
        tr("Research question", "研究问题"),
        value=tr(
            "Evaluate a cross-sectional momentum strategy across this ETF universe against the selected benchmark. Explain performance and risks.",
            "评估当前 ETF 股票池的横截面动量策略，与所选基准比较，并解释策略表现和风险。"
        ),
        height=100,
    )
    run_agent = st.button(tr("Run AI research workflow", "运行 AI 研究工作流"), key="run_quant_agent")
    signature = (tuple(tickers), benchmark, start, end, data_source, strategy_choice,
                 lookback, skip_recent, top_n, fee, slippage, agent_query,
                 ollama_enabled, ollama_model, ollama_base_url)
    if run_agent or st.session_state.get("agent_inputs") != signature:
        for suffix in ("report", "comparison", "backtest"):
            st.session_state.pop("quantpilot_agent_" + suffix, None)
    if run_agent:
        if not tickers or start >= end:
            st.error(tr("Check the universe and date range first.", "请先检查股票池和日期范围。"))
        else:
            with st.spinner(tr("Agent is planning, fetching data, backtesting and writing the report...", "Agent 正在规划研究、获取数据、执行回测并撰写报告...")):
                try:
                    from agents.graph import run_quant_agent
                    agent_end = str(end + pd.Timedelta(days=1)) if data_source == "yfinance" else str(end)
                    agent_config = {
                        "tickers": [ticker for ticker in tickers if ticker != benchmark],
                        "benchmark": benchmark,
                        "start": str(start),
                        "end": agent_end,
                        "lookback": lookback,
                        "skip_recent": skip_recent,
                        "top_n": top_n,
                        "fee_bps": fee,
                        "slippage_bps": slippage,
                        "data_source": data_source,
                        "ollama_enabled": ollama_enabled,
                        "ollama_model": ollama_model,
                        "ollama_base_url": ollama_base_url,
                    }
                    if strategy_choice != "auto":
                        agent_config["strategy"] = strategy_choice
                    agent_result = run_quant_agent(agent_query, agent_config)
                    st.session_state["agent_inputs"] = signature
                    st.session_state["quantpilot_agent_report"] = agent_result["report"]
                    st.session_state["quantpilot_agent_comparison"] = agent_result["comparison"]
                    st.session_state["quantpilot_agent_backtest"] = agent_result["backtest"]
                except Exception as exc:
                    st.error(tr("Agent workflow failed", "Agent 工作流执行失败"))
                    st.exception(exc)

    if "quantpilot_agent_report" in st.session_state:
        agent_comparison = st.session_state["quantpilot_agent_comparison"]
        strategy_metrics = agent_comparison["strategy"]
        benchmark_metrics = agent_comparison["benchmark"]
        st.subheader(tr("Agent research results", "Agent 研究结果"))
        metric_cols = st.columns(4)
        metric_cols[0].metric(tr("Strategy CAGR", "策略年化收益"), f"{strategy_metrics['cagr']:.2%}")
        metric_cols[1].metric("Sharpe", f"{strategy_metrics['sharpe']:.2f}")
        metric_cols[2].metric(tr("Maximum drawdown", "最大回撤"), f"{strategy_metrics['max_drawdown']:.2%}")
        metric_cols[3].metric(tr("Benchmark CAGR", "基准年化收益"), f"{benchmark_metrics['cagr']:.2%}")
        agent_bt = st.session_state["quantpilot_agent_backtest"]
        st.line_chart(agent_bt["equity"])
        st.markdown(st.session_state["quantpilot_agent_report"])
        st.download_button(
            tr("Download AI research report", "下载 AI 研究报告"),
            st.session_state["quantpilot_agent_report"].encode("utf-8"),
            "quantpilot_research_report.md",
            "text/markdown",
            key="download_agent_report",
        )

if run:
    if not tickers or start >= end:
        st.error(tr("Enter valid tickers and a start date earlier than the end date.", "请输入有效股票代码，并确保开始日期早于结束日期。"))
        st.stop()
    requested = tickers if benchmark in tickers else tickers + [benchmark]
    with st.spinner(tr("Downloading data and running research...", "正在下载行情数据并运行研究...")):
        try:
            provider_end = str(end + pd.Timedelta(days=1)) if data_source == "yfinance" else str(end)
            raw = load_market_data(requested, str(start), provider_end, source=data_source)
            close = raw.pivot(index="date", columns="ticker", values="close").sort_index()
            if benchmark not in close:
                raise ValueError(tr(f"Benchmark {benchmark} is unavailable.", f"无法获取基准 {benchmark} 的数据。"))
            assets = [t for t in tickers if t != benchmark and t in close.columns]
            if not assets:
                raise ValueError(tr("Add at least one investable asset other than the benchmark.", "请至少添加一个不同于基准指数的可投资资产。"))
            prices = close[assets].dropna(how="all").ffill()
            scores = (
                mean_reversion_scores(prices, period=14, oversold_threshold=30.0)
                if strategy == "mean_reversion"
                else momentum_scores(prices, lookback, skip_recent)
            )
            weights = equal_weight_top_n(scores, top_n)
            result = run_portfolio_backtest(prices, weights, fee, slippage)
            bench = close[benchmark].pct_change().reindex(result.index).fillna(0)
            comparison = compare_to_benchmark(result.portfolio_return, bench)
        except Exception as exc:
            st.error(tr("Research run failed", "研究运行失败"))
            st.exception(exc)
            st.stop()

    m = comparison["strategy"]
    bm = comparison["benchmark"]
    st.subheader(tr("Performance overview", "绩效概览"))
    cols = st.columns(5)
    cols[0].metric(tr("Portfolio return", "组合收益率"), f"{m['total_return']:.1%}")
    cols[1].metric("CAGR", f"{m['cagr']:.1%}")
    cols[2].metric("Sharpe", f"{m['sharpe']:.2f}")
    cols[3].metric(tr("Max drawdown", "最大回撤"), f"{m['max_drawdown']:.1%}")
    cols[4].metric(tr("Volatility", "年化波动率"), f"{m['volatility']:.1%}")

    equity = pd.DataFrame({"QuantPilot": result.equity, benchmark: (1 + bench).cumprod()})
    st.plotly_chart(px.line(
        equity,
        title=tr("Growth of $1 (hypothetical)", "1 美元累计净值曲线（模拟）"),
        labels={"value": tr("Portfolio value", "组合净值"), "index": tr("Date", "日期")}
    ), use_container_width=True)

    left, right = st.columns(2)
    with left:
        st.subheader(tr("Benchmark comparison", "基准对比"))
        comparison_table = pd.DataFrame(
            [m, bm],
            index=["QuantPilot", benchmark]
        ).rename(columns={
            "total_return": tr("Total return", "总收益率"),
            "cagr": "CAGR",
            "sharpe": "Sharpe",
            "max_drawdown": tr("Max drawdown", "最大回撤"),
            "volatility": tr("Volatility", "波动率"),
        })
        st.dataframe(comparison_table.style.format("{:.3f}"), use_container_width=True)
    with right:
        st.subheader(tr("Latest target allocation", "最新目标持仓"))
        alloc = weights.iloc[-1]
        alloc = alloc[alloc > 0].sort_values(ascending=False)
        if not alloc.empty:
            st.plotly_chart(px.pie(
                values=alloc.values,
                names=alloc.index,
                title=tr("Portfolio weights", "组合权重")
            ), use_container_width=True)
        else:
            st.warning(tr("No positive momentum candidates on the latest date.", "最新日期没有符合条件的正动量标的。"))

    st.subheader(tr("Backtest diagnostics", "回测明细"))
    st.dataframe(result.tail(20), use_container_width=True)
    download_left, download_right = st.columns(2)
    with download_left:
        st.download_button(
            tr("Download backtest CSV", "下载回测数据 CSV"),
            result.to_csv().encode("utf-8"),
            f"quantpilot_{data_source}_backtest.csv",
            "text/csv",
            use_container_width=True
        )
    with download_right:
        st.download_button(
            tr("Download target weights", "下载目标持仓权重"),
            weights.to_csv().encode("utf-8"),
            f"quantpilot_{data_source}_weights.csv",
            "text/csv",
            use_container_width=True
        )
elif "quantpilot_agent_report" not in st.session_state:
    st.subheader(tr("Start a research experiment", "开始量化研究"))
    st.markdown(tr(
        "Choose a market, universe, benchmark, date range, momentum parameters and trading costs in the sidebar. Optionally enable a local Ollama model for private research commentary.",
        "在左侧设置 ETF 股票池、基准指数、日期范围、动量参数和交易成本，然后运行研究。Dashboard 将展示绩效、风险、持仓配置，并支持下载 CSV 结果。"
    ))
    st.markdown(tr(
        "**Strategies:** long-only momentum or RSI mean reversion with equal-weight top-N allocation. No live trading or investment advice.",
        "**可选策略：** 横截面动量或 RSI 均值回归 + Top-N 等权配置，仅支持做多。不提供实盘交易或投资建议。"
    ))
