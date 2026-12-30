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


def test_local_planner_can_select_strategy(monkeypatch):
    import agents.graph as graph_module

    monkeypatch.setattr(
        graph_module, "generate_local_plan",
        lambda *args, **kwargs: {"strategy": "mean_reversion", "rationale": "The request asks for RSI oversold signals."},
    )
    result = graph_module.plan_research({
        "query": "Find oversold names",
        "config": {"ollama_enabled": True},
    })
    assert result["config"]["strategy"] == "mean_reversion"
    assert "RSI" in result["config"]["strategy_note"]


def test_local_planner_failure_uses_deterministic_fallback(monkeypatch):
    import agents.graph as graph_module

    def fail(*args, **kwargs):
        raise RuntimeError("Ollama offline")

    monkeypatch.setattr(graph_module, "generate_local_plan", fail)
    result = graph_module.plan_research({
        "query": "Test momentum",
        "config": {"ollama_enabled": True},
    })
    assert result["config"]["strategy"] == "momentum"
    assert "fallback" in result["config"]["planner_rationale"]
