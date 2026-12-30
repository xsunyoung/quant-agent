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
