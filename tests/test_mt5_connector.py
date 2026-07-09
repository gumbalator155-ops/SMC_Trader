"""Tests for the MetaTrader 5 connector wrapper."""

from __future__ import annotations

from collections import namedtuple
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from config.settings import AppSettings, LoggingSettings, PathSettings
from src.mt5 import MT5Connector
from src.utils import LoggerFactory


@dataclass(slots=True)
class FakeMT5Module:
    """Small fake of the official MetaTrader5 package for tests."""

    TIMEFRAME_M15: int = 15
    initialized: bool = False
    shutdown_called: bool = False
    initialize_kwargs: dict[str, Any] = field(default_factory=dict)

    def initialize(self, **kwargs: Any) -> bool:
        """Simulate successful MetaTrader5.initialize()."""
        self.initialize_kwargs = kwargs
        self.initialized = True
        return True

    def shutdown(self) -> None:
        """Simulate MetaTrader5.shutdown()."""
        self.shutdown_called = True
        self.initialized = False

    def account_info(self) -> Any:
        """Return fake account information."""
        account_info = namedtuple("AccountInfo", ["login", "server", "balance"])
        return account_info(login=123456, server="Demo-Server", balance=10_000.0)

    def terminal_info(self) -> Any:
        """Return fake terminal information."""
        terminal_info = namedtuple("TerminalInfo", ["connected", "name"])
        return terminal_info(connected=True, name="MetaTrader 5")

    def symbol_info(self, symbol: str) -> Any:
        """Return fake symbol information."""
        symbol_info = namedtuple("SymbolInfo", ["name", "visible"])
        return symbol_info(name=symbol, visible=True)

    def symbol_info_tick(self, symbol: str) -> Any:
        """Return a fake symbol tick."""
        tick_info = namedtuple("TickInfo", ["symbol", "bid", "ask"])
        return tick_info(symbol=symbol, bid=1.1, ask=1.2)

    def copy_rates_from_pos(
        self,
        symbol: str,
        timeframe: int,
        start_position: int,
        count: int,
    ) -> list[dict[str, Any]]:
        """Return fake historical rates."""
        return [
            {
                "symbol": symbol,
                "timeframe": timeframe,
                "start_position": start_position,
                "count": count,
            }
        ]

    def last_error(self) -> tuple[int, str]:
        """Return a fake MetaTrader5 last error value."""
        return (0, "OK")


def _make_connector(tmp_path: Path, fake_mt5: FakeMT5Module) -> MT5Connector:
    """Build a connector with injected fake MetaTrader5 module."""
    settings = AppSettings(
        paths=PathSettings(
            project_root=tmp_path,
            logs_dir=tmp_path / "logs",
            data_dir=tmp_path / "data",
        ),
        logging=LoggingSettings(file_name="mt5-test.log"),
    )
    logger = LoggerFactory.configure(settings.logging, settings.paths.logs_dir)
    connector = MT5Connector(settings.mt5, logger)
    connector._mt5_module = fake_mt5
    return connector


def test_mt5_connector_connection_and_read_methods(tmp_path: Path) -> None:
    """Connector should initialize, check connection and read infrastructure data."""
    fake_mt5 = FakeMT5Module()
    connector = _make_connector(tmp_path, fake_mt5)

    assert connector.initialize() is True
    assert connector.check_connection() is True
    assert connector.account_info() == {
        "login": 123456,
        "server": "Demo-Server",
        "balance": 10_000.0,
    }
    assert connector.terminal_info() == {
        "connected": True,
        "name": "MetaTrader 5",
    }
    assert connector.symbol_info() == {"name": "EURUSD", "visible": True}
    assert connector.symbol_tick() == {"symbol": "EURUSD", "bid": 1.1, "ask": 1.2}
    assert connector.get_rates() == [
        {
            "symbol": "EURUSD",
            "timeframe": 15,
            "start_position": 0,
            "count": 500,
        }
    ]
    assert connector.shutdown() is True
    assert fake_mt5.shutdown_called is True
