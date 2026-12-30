from agents.graph import plan_research, build_quant_graph

def test_planner_uses_safe_defaults_and_preserves_query():
    state = {"query": "Test cross-sectional momentum", "config": {"tickers": ["QQQ"]}}
    result = plan_research(state)
    config = result["config"]
    assert config["tickers"] == ["QQQ"]
    assert config["benchmark"] == "SPY"
    assert config["lookback"] == 126
    assert config["top_n"] == 3

def test_planner_selects_mean_reversion_from_research_question():
    result = plan_research({"query": "Please test mean reversion", "config": {}})
    assert result["config"]["strategy"] == "mean_reversion"
    assert "RSI mean reversion" in result["config"]["strategy_note"]

def test_langgraph_compiles():
    graph = build_quant_graph()
    assert graph is not None
