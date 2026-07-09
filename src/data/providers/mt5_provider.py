"""MetaTrader 5 implementation of the DataProvider interface."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Sequence

import MetaTrader5 as mt5

from src.data.interfaces import DataProvider
from src.data.models import Bar, Tick, MarketDataError, DataValidationError
from src.mt5.connector import MT5Connector


class MT5DataProvider(DataProvider):
    """Provides market data by interacting with MetaTrader 5 terminal."""

    def __init__(self, connector: MT5Connector, logger: logging.Logger | None = None):
        self._connector = connector
        self._logger = logger or logging.getLogger(__name__)

    def get_bars(
        self, 
        symbol: str, 
        timeframe: str, 
        count: int, 
        start_pos: int = 0
    ) -> Sequence[Bar]:
        """Fetch historical bars from MT5 and convert them to domain models."""
        try:
            # Map string timeframe to MT5 timeframe constant
            tf = self._map_timeframe(timeframe)
            
            rates = mt5.copy_rates_from_pos(symbol, tf, start_pos, count)
            if rates is None:
                self._logger.error("Failed to fetch rates for %s: %s", symbol, mt5.last_error())
                raise MarketDataError(f"MT5 copy_rates_from_pos returned None for {symbol}")

            return [
                Bar(
                    time=datetime.fromtimestamp(r[0]),
                    open=float(r[1]),
                    high=float(r[2]),
                    low=float(r[3]),
                    close=float(r[4]),
                    tick_volume=int(r[5]),
                    spread=int(r[6]),
                    real_volume=int(r[7]),
                )
                for r in rates
            ]
        except Exception as e:
            self._logger.exception("Error occurred while fetching bars for %s", symbol)
            raise MarketDataError(f"Failed to get bars for {symbol}") from e

    def get_tick(self, symbol: str) -> Tick | None:
        """Fetch the latest tick for a symbol from MT5."""
        try:
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                self._logger.warning("No tick available for %s", symbol)
                return None

            return Tick(
                time=datetime.fromtimestamp(tick.time),
                bid=float(tick.bid),
                ask=float(tick.ask),
                last=float(tick.last),
                volume=int(tick.volume),
                flags=int(tick.flags),
            )
        except Exception as e:
            self._logger.exception("Error occurred while fetching tick for %s", symbol)
            raise MarketDataError(f"Failed to get tick for {symbol}") from e

    def get_ticks(
        self, 
        symbol: str, 
        from_time: datetime, 
        to_time: datetime
    ) -> Sequence[Tick]:
        """Fetch ticks within a specific time range from MT5."""
        try:
            ticks = mt5.copy_ticks_range(
                symbol, 
                from_time, 
                to_time, 
                mt5.COPY_TICKS_ALL
            )
            if ticks is None:
                self._logger.error("Failed to fetch ticks for %s: %s", symbol, mt5.last_error())
                raise MarketDataError(f"MT5 copy_ticks_range returned None for {symbol}")

            return [
                Tick(
                    time=datetime.fromtimestamp(t[0]),
                    bid=float(t[1]),
                    ask=float(t[2]),
                    last=float(t[3]),
                    volume=int(t[4]),
                    flags=int(t[5]),
                )
                for t in ticks
            ]
        except Exception as e:
            self._logger.exception("Error occurred while fetching ticks for %s", symbol)
            raise MarketDataError(f"Failed to get ticks for {symbol}") from e

    def _map_timeframe(self, timeframe: str) -> int:
        """Map a timeframe string (e.g., 'M15') to an MT5 timeframe constant."""
        mapping = {
            "M1": mt5.TIMEFRAME_M1,
            "M5": mt5.TIMEFRAME_M5,
            "M15": mt5.TIMEFRAME_M15,
            "M30": mt5.TIMEFRAME_M30,
            "H1": mt5.TIMEFRAME_H1,
            "H4": mt5.TIMEFRAME_H4,
            "D1": mt5.TIMEFRAME_D1,
        }
        try:
            return mapping[timeframe.upper()]
        except KeyError:
            self._logger.error("Unsupported timeframe: %s", timeframe)
            raise DataValidationError(f"Unsupported timeframe: {timeframe}")
