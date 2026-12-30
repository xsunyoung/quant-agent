from __future__ import annotations

import json
import urllib.error
import urllib.request


def generate_local_analysis(prompt: str, model: str = "qwen2.5:7b",
                            base_url: str = "http://localhost:11434", timeout: int = 90) -> str:
    """Generate commentary through local Ollama; research data is not sent to a cloud API."""
    url = base_url.rstrip("/") + "/api/chat"
    payload = {
        "model": model, "stream": False,
        "messages": [
            {"role": "system", "content": (
                "You are a cautious quantitative research analyst. Explain only supplied "
                "historical results. Never predict returns, invent data, or give personalized "
                "investment advice. Distinguish evidence from limitations."
            )},
            {"role": "user", "content": prompt},
        ],
        "options": {"temperature": 0.2},
    }
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot reach local Ollama at {url}; start Ollama and pull {model}. {exc}") from exc
    content = result.get("message", {}).get("content", "").strip()
    if not content:
        raise RuntimeError("Ollama returned an empty response")
    return content


def generate_local_plan(
    research_question: str,
    model: str = "qwen2.5:7b",
    base_url: str = "http://localhost:11434",
    timeout: int = 90,
) -> dict:
    """Ask local Ollama for a constrained strategy choice; validate its JSON before use."""
    url = base_url.rstrip("/") + "/api/chat"
    payload = {
        "model": model,
        "stream": False,
        "format": "json",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a quantitative research task planner. Return one JSON object only "
                    "with keys strategy and rationale. strategy must be exactly momentum or "
                    "mean_reversion. Choose mean_reversion only when the user explicitly asks "
                    "for oversold/RSI/mean-reversion behavior; otherwise choose momentum. "
                    "Do not provide code, tickers, trading orders, forecasts, or extra keys."
                ),
            },
            {"role": "user", "content": research_question[:4000]},
        ],
        "options": {"temperature": 0},
    }
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
        content = result.get("message", {}).get("content", "")
        plan = json.loads(content)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, TypeError) as exc:
        raise RuntimeError(f"Local Ollama planner failed at {url}: {exc}") from exc
    strategy = plan.get("strategy") if isinstance(plan, dict) else None
    if strategy not in {"momentum", "mean_reversion"}:
        raise RuntimeError("Ollama planner returned an unsupported strategy")
    rationale = str(plan.get("rationale", ""))[:400]
    return {"strategy": strategy, "rationale": rationale}
