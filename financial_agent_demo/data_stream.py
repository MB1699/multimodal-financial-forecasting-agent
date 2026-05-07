from __future__ import annotations

from datetime import datetime
from typing import Any

import requests
import yfinance as yf

from financial_agent_demo.models import PriceTick

NEWS_API_URL = "https://newsapi.org/v2/top-headlines"


def fetch_latest_price(ticker: str) -> PriceTick:
    """Fetch the latest minute-level close for a ticker."""
    history = yf.Ticker(ticker).history(period="1d", interval="1m", auto_adjust=True)
    if history.empty:
        history = yf.Ticker(ticker).history(period="5d", interval="5m", auto_adjust=True)
    if history.empty:
        raise RuntimeError(f"No price data returned for {ticker}.")

    latest_row = history.tail(1)
    latest_timestamp = latest_row.index[0].to_pydatetime()
    latest_price = float(latest_row["Close"].iloc[0])
    return PriceTick(timestamp=latest_timestamp, price=latest_price)


def fetch_headlines(query: str, api_key: str | None, page_size: int) -> list[str]:
    """Fetch business headlines or fall back to deterministic mock headlines."""
    if not api_key:
        return mock_headlines(query)

    params = {
        "apiKey": api_key,
        "q": query,
        "language": "en",
        "pageSize": page_size,
        "category": "business",
    }
    try:
        response = requests.get(NEWS_API_URL, params=params, timeout=15)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        articles = payload.get("articles", [])
        titles = [article.get("title", "").strip() for article in articles if article.get("title")]
        return titles or mock_headlines(query)
    except requests.RequestException:
        return mock_headlines(query)


def mock_headlines(query: str) -> list[str]:
    subject = query.split()[0]
    today = datetime.now().strftime("%H:%M")
    return [
        f"{subject} investors weigh fresh product momentum heading into the close ({today})",
        f"Analysts debate whether {subject} can sustain current valuation after recent rally",
        f"Macro uncertainty keeps traders focused on {subject} as tech leadership rotates",
        f"Portfolio managers watch {subject} headlines for clues on near-term risk appetite",
    ]
