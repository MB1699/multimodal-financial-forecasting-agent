from __future__ import annotations

from collections import deque

from financial_agent_demo.models import PriceTick, TechnicalIndicators


class TechnicalFeatureEngineer:
    """Calculates rolling technical indicators from incoming ticks."""

    def __init__(self, moving_average_window: int = 14, rsi_window: int = 14, max_points: int = 120) -> None:
        self.moving_average_window = moving_average_window
        self.rsi_window = rsi_window
        self.prices: deque[PriceTick] = deque(maxlen=max_points)

    def update(self, price_tick: PriceTick) -> TechnicalIndicators:
        self.prices.append(price_tick)
        price_values = [tick.price for tick in self.prices]

        moving_average = self._moving_average(price_values)
        rsi = self._rsi(price_values)
        return TechnicalIndicators(
            moving_average=moving_average,
            rsi=rsi,
            sample_size=len(price_values),
        )

    def price_history(self) -> list[PriceTick]:
        return list(self.prices)

    def _moving_average(self, prices: list[float]) -> float | None:
        if len(prices) < self.moving_average_window:
            return None
        window = prices[-self.moving_average_window :]
        return sum(window) / len(window)

    def _rsi(self, prices: list[float]) -> float | None:
        if len(prices) < self.rsi_window + 1:
            return None

        deltas = [current - previous for previous, current in zip(prices[-(self.rsi_window + 1) : -1], prices[-self.rsi_window :])]
        gains = [delta for delta in deltas if delta > 0]
        losses = [abs(delta) for delta in deltas if delta < 0]

        average_gain = sum(gains) / self.rsi_window
        average_loss = sum(losses) / self.rsi_window

        if average_loss == 0:
            return 100.0

        relative_strength = average_gain / average_loss
        return 100 - (100 / (1 + relative_strength))

