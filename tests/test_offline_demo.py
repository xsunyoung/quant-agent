from pathlib import Path

import pandas as pd
import pytest

from quant.data.loader import load_market_data


def test_demo_stable_across_windows_and_universes():
    full = load_market_data(["AAA", "BBB"], "2023-01-01", "2024-12-31", "demo")
    subset = load_market_data(["BBB"], "2024-01-01", "2024-06-28", "demo")
    selection = full.loc[(full.ticker == "BBB") & full.date.between("2024-01-01", "2024-06-28")]
    pd.testing.assert_frame_equal(subset, selection.reset_index(drop=True))
    assert subset.date.iloc[-1] == pd.Timestamp("2024-06-28")


@pytest.mark.parametrize("query,strategy", [("评估动量策略", "momentum"), ("评估 RSI 均值回归策略", "mean_reversion")])
def test_offline_agent(query, strategy, monkeypatch):
    from agents.graph import run_quant_agent

    def reject(*args, **kwargs):
        pytest.fail("Demo contacted a market data provider")

    monkeypatch.setattr("quant.data.loader.yf.download", reject)
    result = run_quant_agent(query, dict(data_source="demo", start="2020-01-01", end="2024-12-31"))
    assert result["config"]["strategy"] == strategy
    assert "Synthetic data" in result["report"]
    assert result["backtest"].equity.notna().all()
    assert result["weights"].sum(axis=1).gt(0).any()


def test_dashboard_demo():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app/dashboard.py"), default_timeout=45).run()
    app.selectbox(key="qp_language").select("简体中文").run()
    provider = next(w for w in app.selectbox if w.label == "行情数据源")
    provider.select("demo").run()
    app.button(key="run_quant_agent").click().run()
    assert not app.exception and not app.error
    assert any("Synthetic data" in w.value for w in app.markdown)
    app.text_area[0].set_value("评估 RSI 均值回归策略").run()
    assert not any("Synthetic data" in w.value for w in app.markdown)
    assert not app.exception
