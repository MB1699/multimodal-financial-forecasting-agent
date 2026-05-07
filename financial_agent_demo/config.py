from __future__ import annotations

import os
from dataclasses import dataclass


def _clean_optional_key(value: str | None) -> str | None:
    if value is None:
        return None

    normalized = value.strip()
    if not normalized:
        return None

    placeholder_markers = {
        "your_newsapi_key",
        "your_openai_key",
        "your_api_key",
        "replace_me",
        "changeme",
    }
    if normalized.lower() in placeholder_markers:
        return None

    return normalized


@dataclass(slots=True)
class AgentSettings:
    ticker: str = "AAPL"
    company_name: str = "Apple"
    news_query: str = "Apple stock"
    stream_interval_seconds: int = 30
    dashboard_refresh_seconds: int = 5
    moving_average_window: int = 14
    rsi_window: int = 14
    max_points: int = 120
    news_page_size: int = 5
    news_api_key: str | None = None
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"

    @classmethod
    def from_env(cls) -> "AgentSettings":
        ticker = os.getenv("FIN_TICKER", "AAPL").upper()
        company_name = os.getenv("FIN_COMPANY_NAME", ticker)
        news_query = os.getenv("FIN_NEWS_QUERY", f"{company_name} stock")
        return cls(
            ticker=ticker,
            company_name=company_name,
            news_query=news_query,
            stream_interval_seconds=int(os.getenv("FIN_STREAM_INTERVAL_SECONDS", "30")),
            dashboard_refresh_seconds=int(os.getenv("FIN_DASHBOARD_REFRESH_SECONDS", "5")),
            moving_average_window=int(os.getenv("FIN_MOVING_AVERAGE_WINDOW", "14")),
            rsi_window=int(os.getenv("FIN_RSI_WINDOW", "14")),
            max_points=int(os.getenv("FIN_MAX_POINTS", "120")),
            news_page_size=int(os.getenv("FIN_NEWS_PAGE_SIZE", "5")),
            news_api_key=_clean_optional_key(os.getenv("NEWSAPI_KEY")),
            openai_api_key=_clean_optional_key(os.getenv("OPENAI_API_KEY")),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        )
