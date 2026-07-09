"""MetaTrader 5 connector for infrastructure operations without trading."""

from __future__ import annotations

import importlib
import logging
from dataclasses import dataclass, field
from typing import Any

from config.settings import MT5Settings, TimeFrame


@dataclass(slots=True)
class MT5Connector:
    """Safe wrapper around the official MetaTrader5 Python package."""

    settings: MT5Settings
    logger: logging.Logger
    _mt5_module: Any | None = field(default=None, init=False, repr=False)
    _initialized: bool = field(default=False, init=False, repr=False)

    def initialize(self) -> bool:
        """Initialize connection to the MetaTrader 5 terminal."""
        try:
            mt5 = self._load_mt5_module()
            if mt5 is None:
                return False

            is_initialized = bool(mt5.initialize(**self._build_initialize_kwargs()))
            if not is_initialized:
                self._initialized = False
                self.logger.error(
                    "MT5 initialization failed: %s",
                    self._last_error(mt5),
                )
                return False

            self._initialized = True
            self.logger.info("MT5 connection initialized.")
            return True
        except Exception:
            self._initialized = False
            self.logger.exception("Unexpected MT5 initialization error.")
            return False

    def shutdown(self) -> bool:
        """Shutdown connection to the MetaTrader 5 terminal."""
        try:
            if self._mt5_module is None or not self._initialized:
                self.logger.info("MT5 shutdown skipped: connection is not initialized.")
                return True
            self._mt5_module.shutdown()
            self.logger.info("MT5 connection closed.")
            return True
        except Exception:
            self.logger.exception("Unexpected MT5 shutdown error.")
            return False
        finally:
            self._initialized = False

    def account_info(self) -> dict[str, Any] | None:
        """Return MetaTrader 5 account information as a dictionary."""
        try:
            if not self._ensure_initialized():
                return None
            account = self._mt5_module.account_info()
            if account is None:
                self.logger.error(
                    "MT5 account info is unavailable: %s",
                    self._last_error(self._mt5_module),
                )
                return None
            return self._to_dict(account)
        except Exception:
            self.logger.exception("Failed to read MT5 account information.")
            return None

    def terminal_info(self) -> dict[str, Any] | None:
        """Return MetaTrader 5 terminal information as a dictionary."""
        try:
            if not self._ensure_initialized():
                return None
            terminal = self._mt5_module.terminal_info()
            if terminal is None:
                self.logger.error(
                    "MT5 terminal info is unavailable: %s",
                    self._last_error(self._mt5_module),
                )
                return None
            return self._to_dict(terminal)
        except Exception:
            self.logger.exception("Failed to read MT5 terminal information.")
            return None

    def get_rates(
        self,
        symbol: str | None = None,
        timeframe: TimeFrame | None = None,
        count: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return historical rates without performing market analysis."""
        try:
            if not self._ensure_initialized():
                return []

            selected_symbol = symbol or self.settings.symbol
            selected_timeframe = timeframe or self.settings.timeframe
            selected_count = count or self.settings.rates_count
            mt5_timeframe = self._resolve_timeframe(self._mt5_module, selected_timeframe)
            if mt5_timeframe is None:
                return []

            rates = self._mt5_module.copy_rates_from_pos(
                selected_symbol,
                mt5_timeframe,
                self.settings.rates_start_position,
                selected_count,
            )
            if rates is None:
                self.logger.error(
                    "MT5 rates are unavailable for %s %s: %s",
                    selected_symbol,
                    selected_timeframe.value,
                    self._last_error(self._mt5_module),
                )
                return []
            return self._rates_to_dicts(rates)
        except Exception:
            self.logger.exception("Failed to read MT5 rates.")
            return []

    def symbol_info(self, symbol: str | None = None) -> dict[str, Any] | None:
        """Return symbol metadata as a dictionary."""
        try:
            if not self._ensure_initialized():
                return None
            selected_symbol = symbol or self.settings.symbol
            info = self._mt5_module.symbol_info(selected_symbol)
            if info is None:
                self.logger.error(
                    "MT5 symbol info is unavailable for %s: %s",
                    selected_symbol,
                    self._last_error(self._mt5_module),
                )
                return None
            return self._to_dict(info)
        except Exception:
            self.logger.exception("Failed to read MT5 symbol information.")
            return None

    def symbol_tick(self, symbol: str | None = None) -> dict[str, Any] | None:
        """Return the latest symbol tick as a dictionary."""
        try:
            if not self._ensure_initialized():
                return None
            selected_symbol = symbol or self.settings.symbol
            tick = self._mt5_module.symbol_info_tick(selected_symbol)
            if tick is None:
                self.logger.error(
                    "MT5 symbol tick is unavailable for %s: %s",
                    selected_symbol,
                    self._last_error(self._mt5_module),
                )
                return None
            return self._to_dict(tick)
        except Exception:
            self.logger.exception("Failed to read MT5 symbol tick.")
            return None

    def check_connection(self) -> bool:
        """Check that the terminal and account are available."""
        try:
            if not self._ensure_initialized():
                return False
            terminal = self.terminal_info()
            account = self.account_info()
            if terminal is None or account is None:
                self.logger.error("MT5 connection check failed.")
                return False
            self.logger.info(
                "MT5 connection check passed. Account=%s, server=%s.",
                account.get("login", "unknown"),
                account.get("server", "unknown"),
            )
            return True
        except Exception:
            self.logger.exception("Failed to check MT5 connection.")
            return False

    def _load_mt5_module(self) -> Any | None:
        """Load the official MetaTrader5 package lazily."""
        try:
            if self._mt5_module is not None:
                return self._mt5_module
            self._mt5_module = importlib.import_module("MetaTrader5")
            return self._mt5_module
        except ImportError:
            self.logger.error(
                "Official MetaTrader5 package is not installed or is unavailable "
                "for this platform."
            )
            return None
        except Exception:
            self.logger.exception("Failed to import MetaTrader5 package.")
            return None

    def _build_initialize_kwargs(self) -> dict[str, Any]:
        """Build keyword arguments for MetaTrader5.initialize()."""
        try:
            initialize_kwargs: dict[str, Any] = {
                "timeout": self.settings.connection_timeout_ms,
            }
            if self.settings.login is not None:
                initialize_kwargs["login"] = self.settings.login
                if self.settings.password:
                    initialize_kwargs["password"] = self.settings.password
                if self.settings.server:
                    initialize_kwargs["server"] = self.settings.server
            elif self.settings.password or self.settings.server:
                self.logger.warning(
                    "MT5 password/server settings are ignored because login is absent."
                )
            return initialize_kwargs
        except Exception:
            self.logger.exception("Failed to build MT5 initialization arguments.")
            return {}

    def _ensure_initialized(self) -> bool:
        """Return whether the connector has an initialized MT5 session."""
        try:
            if self._mt5_module is None or not self._initialized:
                self.logger.error("MT5 connector is not initialized.")
                return False
            return True
        except Exception:
            self.logger.exception("Failed to check MT5 initialization state.")
            return False

    def _last_error(self, mt5: Any) -> str:
        """Return a readable MetaTrader 5 last_error value."""
        try:
            last_error = getattr(mt5, "last_error", None)
            if callable(last_error):
                return str(last_error())
            return "last_error is unavailable"
        except Exception:
            self.logger.exception("Failed to read MT5 last_error value.")
            return "last_error is unavailable"

    def _resolve_timeframe(self, mt5: Any, timeframe: TimeFrame) -> Any | None:
        """Resolve project timeframe enum to the MetaTrader5 constant."""
        try:
            timeframe_attribute = f"TIMEFRAME_{timeframe.value}"
            mt5_timeframe = getattr(mt5, timeframe_attribute, None)
            if mt5_timeframe is None:
                self.logger.error(
                    "MT5 timeframe constant '%s' is unavailable.",
                    timeframe_attribute,
                )
                return None
            return mt5_timeframe
        except Exception:
            self.logger.exception("Failed to resolve MT5 timeframe '%s'.", timeframe)
            return None

    def _to_dict(self, data: Any) -> dict[str, Any] | None:
        """Convert MT5 namedtuple-like objects to dictionaries."""
        try:
            if data is None:
                return None
            if isinstance(data, dict):
                return data
            as_dict = getattr(data, "_asdict", None)
            if callable(as_dict):
                return dict(as_dict())
            return {
                key: getattr(data, key)
                for key in dir(data)
                if not key.startswith("_") and not callable(getattr(data, key))
            }
        except Exception:
            self.logger.exception("Failed to convert MT5 object to dictionary.")
            return None

    def _rates_to_dicts(self, rates: Any) -> list[dict[str, Any]]:
        """Convert MT5 rates to a list of dictionaries."""
        try:
            dtype = getattr(rates, "dtype", None)
            dtype_names = getattr(dtype, "names", None)
            if dtype_names:
                return [
                    {
                        str(field_name): self._normalize_value(row[field_name])
                        for field_name in dtype_names
                    }
                    for row in rates
                ]

            if isinstance(rates, list):
                return [self._rate_item_to_dict(rate) for rate in rates]

            tolist = getattr(rates, "tolist", None)
            if callable(tolist):
                listed_rates = tolist()
                if isinstance(listed_rates, list):
                    return [self._rate_item_to_dict(rate) for rate in listed_rates]
            self.logger.error("Unsupported MT5 rates format: %s", type(rates).__name__)
            return []
        except Exception:
            self.logger.exception("Failed to convert MT5 rates to dictionaries.")
            return []

    def _rate_item_to_dict(self, rate: Any) -> dict[str, Any]:
        """Convert one rate item to a dictionary."""
        try:
            if isinstance(rate, dict):
                return {str(key): self._normalize_value(value) for key, value in rate.items()}
            as_dict = getattr(rate, "_asdict", None)
            if callable(as_dict):
                return {
                    str(key): self._normalize_value(value)
                    for key, value in dict(as_dict()).items()
                }
            return {"value": self._normalize_value(rate)}
        except Exception:
            self.logger.exception("Failed to convert one MT5 rate item to dictionary.")
            return {}

    def _normalize_value(self, value: Any) -> Any:
        """Normalize NumPy scalar values returned by MetaTrader5."""
        try:
            item = getattr(value, "item", None)
            if callable(item):
                return item()
            return value
        except Exception:
            self.logger.exception("Failed to normalize MT5 value.")
            return value
