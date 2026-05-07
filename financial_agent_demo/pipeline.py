from __future__ import annotations

import asyncio
import threading
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone

from financial_agent_demo.analyst import FinancialAnalystAgent
from financial_agent_demo.config import AgentSettings
from financial_agent_demo.data_stream import fetch_headlines, fetch_latest_price
from financial_agent_demo.features import TechnicalFeatureEngineer
from financial_agent_demo.models import MarketSnapshot
from financial_agent_demo.sentiment import FinBERTSentimentAnalyzer


class SharedMarketState:
    def __init__(self, max_points: int) -> None:
        self._lock = threading.Lock()
        self._history: deque[MarketSnapshot] = deque(maxlen=max_points)
        self._last_error: str | None = None
        self._last_update: datetime | None = None
        self._is_running = False

    def mark_running(self) -> None:
        with self._lock:
            self._is_running = True

    def mark_stopped(self) -> None:
        with self._lock:
            self._is_running = False

    def push(self, snapshot: MarketSnapshot) -> None:
        with self._lock:
            self._history.append(snapshot)
            self._last_update = snapshot.fetched_at
            self._last_error = None

    def set_error(self, message: str) -> None:
        with self._lock:
            self._last_error = message

    def read(self) -> dict[str, object]:
        with self._lock:
            history = list(self._history)
            return {
                "latest": history[-1] if history else None,
                "history": history,
                "last_error": self._last_error,
                "last_update": self._last_update,
                "is_running": self._is_running,
            }


@dataclass(slots=True)
class PipelineController:
    settings: AgentSettings
    state: SharedMarketState = field(init=False)
    stop_event: threading.Event = field(init=False)
    thread: threading.Thread | None = field(init=False, default=None)

    def __post_init__(self) -> None:
        self.state = SharedMarketState(max_points=self.settings.max_points)
        self.stop_event = threading.Event()

    def start(self) -> None:
        if self.thread and self.thread.is_alive():
            return

        self.thread = threading.Thread(
            target=self._run_forever,
            name=f"financial-stream-{self.settings.ticker.lower()}",
            daemon=True,
        )
        self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()

    def _run_forever(self) -> None:
        asyncio.run(stream_market_loop(self.settings, self.state, self.stop_event))


async def stream_market_loop(
    settings: AgentSettings,
    state: SharedMarketState,
    stop_event: threading.Event,
) -> None:
    sentiment_analyzer = FinBERTSentimentAnalyzer()
    feature_engineer = TechnicalFeatureEngineer(
        moving_average_window=settings.moving_average_window,
        rsi_window=settings.rsi_window,
        max_points=settings.max_points,
    )
    analyst = FinancialAnalystAgent(settings)
    state.mark_running()

    try:
        while not stop_event.is_set():
            try:
                price_tick, headlines = await asyncio.gather(
                    asyncio.to_thread(fetch_latest_price, settings.ticker),
                    asyncio.to_thread(
                        fetch_headlines,
                        settings.news_query,
                        settings.news_api_key,
                        settings.news_page_size,
                    ),
                )
                sentiment = await asyncio.to_thread(sentiment_analyzer.analyze, headlines)
                technicals = feature_engineer.update(price_tick)
                outlook = await analyst.write_outlook(
                    ticker=settings.ticker,
                    company_name=settings.company_name,
                    latest_price=price_tick.price,
                    sentiment=sentiment,
                    technicals=technicals,
                )
                snapshot = MarketSnapshot(
                    ticker=settings.ticker,
                    company_name=settings.company_name,
                    fetched_at=datetime.now(timezone.utc),
                    price_tick=price_tick,
                    headlines=headlines,
                    sentiment=sentiment,
                    technicals=technicals,
                    outlook=outlook,
                )
                state.push(snapshot)
            except Exception as exc:
                state.set_error(str(exc))

            await _sleep_until_next_cycle(settings.stream_interval_seconds, stop_event)
    finally:
        state.mark_stopped()


async def _sleep_until_next_cycle(interval_seconds: int, stop_event: threading.Event) -> None:
    for _ in range(interval_seconds):
        if stop_event.is_set():
            return
        await asyncio.sleep(1)
