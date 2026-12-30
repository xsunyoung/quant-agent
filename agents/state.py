from typing import TypedDict, Any

class QuantResearchState(TypedDict, total=False):
    query: str
    config: dict
    market_data: Any
    benchmark_prices: Any
    prices: Any
    scores: Any
    weights: Any
    backtest: Any
    comparison: dict
    report: str
    errors: list[str]
