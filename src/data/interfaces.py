"""Interfaces for data providers in SMC Trader."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol, Sequence

from src.data.models import Bar, Tick


class DataProvider(Protocol):
    """Interface for fetching market data from different sources."""

    def get_bars(
        self, 
        symbol: str, 
        timeframe: str, 
        count: int, 
        start_pos: int = 0
    ) -> Sequence[Bar]:
        """Fetch a sequence of historical bars."""
        ...

    def get_tick(self, symbol: str) -> Tick | None:
        """Fetch the latest tick for a symbol."""
        ...

    def get_ticks(
        self, 
        symbol: str, 
        from_time: datetime, 
        to_time: datetime
    ) -> Sequence[Tick]:
        """Fetch ticks within a specific time range."""
        ...
