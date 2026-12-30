import json

from agents.graph import analyze_with_local_llm, plan_research


def test_planner_defaults_to_yfinance_and_local_ai_off():
    result = plan_research({"query": "Test momentum", "config": {}})
    assert result["config"]["data_source"] == "yfinance"
    assert result["config"]["ollama_enabled"] is False


def test_local_llm_is_opt_in():
    result = analyze_with_local_llm({
        "config": {"ollama_enabled": False},
        "comparison": {"strategy": {}, "benchmark": {}},
        "query": "Test",
    })
    assert "disabled" in result["ai_analysis"]


def test_planner_rejects_invalid_market_data_source():
    try:
        plan_research({"query": "Test", "config": {"data_source": "unknown"}})
    except ValueError as exc:
        assert "data_source" in str(exc)
    else:
        raise AssertionError("Expected invalid data source to be rejected")
