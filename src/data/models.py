"""Domain models for market data in SMC Trader."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import NamedTuple


@dataclass(frozen=True, slots=True)
class Bar:
    """Represents a single price bar (candle)."""

    time: datetime
    open: float
    high: float
    low: float
    close: float
    tick_volume: int
    spread: int
    real_volume: int


@dataclass(frozen=True, slots=True)
class Tick:
    """Represents a single price tick."""

    time: datetime
    bid: float
    ask: float
    last: float
    volume: int
    flags: int


class MarketDataError(Exception):
    """Base exception for market data operations."""
    pass


class DataValidationError(MarketDataError):
    """Raised when market data fails validation."""
    pass
