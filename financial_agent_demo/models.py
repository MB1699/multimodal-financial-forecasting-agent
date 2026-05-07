from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(slots=True)
class PriceTick:
    timestamp: datetime
    price: float


@dataclass(slots=True)
class SentimentResult:
    label: str
    score: float
    positive_ratio: float
    headline_scores: list[dict[str, float | str]] = field(default_factory=list)


@dataclass(slots=True)
class TechnicalIndicators:
    moving_average: float | None
    rsi: float | None
    sample_size: int


@dataclass(slots=True)
class MarketSnapshot:
    ticker: str
    company_name: str
    fetched_at: datetime
    price_tick: PriceTick
    headlines: list[str]
    sentiment: SentimentResult
    technicals: TechnicalIndicators
    outlook: str

