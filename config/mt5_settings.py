"""MT5 connection and market data settings."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import logging

class TimeFrame(str, Enum):
    """Supported MetaTrader 5 chart timeframes."""

    M1 = "M1"
    M5 = "M5"
    M15 = "M15"
    M30 = "M30"
    H1 = "H1"
    H4 = "H4"
    D1 = "D1"

    @classmethod
    def from_value(cls, value: str, default: "TimeFrame" | None = None) -> "TimeFrame":
        """Return a timeframe enum from a string value."""
        fallback = cls.M15 if default is None else default
        try:
            normalized_value = value.strip().upper()
            for timeframe in cls:
                if timeframe.value == normalized_value:
                    return timeframe
            logging.getLogger(__name__).warning(
                "Unsupported timeframe '%s'. Default '%s' is used.",
                value,
                fallback.value,
            )
            return fallback
        except Exception:
            logging.getLogger(__name__).exception(
                "Failed to parse timeframe. Default '%s' is used.",
                fallback.value,
            )
            return fallback

@dataclass(frozen=True, slots=True)
class MT5Settings:
    """MetaTrader 5 connection and market data settings."""

    login: int | None = None
    password: str | None = field(default=None, repr=False)
    server: str | None = None
    symbol: str = "EURUSD"
    timeframe: TimeFrame = TimeFrame.M15
    rates_count: int = 500
    rates_start_position: int = 0
    connection_timeout_ms: int = 60_000
