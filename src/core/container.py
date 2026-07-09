"""Dependency injection container for SMC Trader."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from config.settings import AppSettings
from src.data.interfaces import DataProvider
from src.data.providers.mt5_provider import MT5DataProvider
from src.mt5.connector import MT5Connector
from src.utils import LoggerFactory


class Container:
    """Simple dependency injection container for managing application components."""

    def __init__(self, settings: AppSettings):
        self._settings = settings
        self._instances: Dict[type, Any] = {}
        self._logger = LoggerFactory.get_logger("smc_trader.container")

    def get(self, cls: type) -> Any:
        """Retrieve a singleton instance of the requested class/interface."""
        if cls in self._instances:
            return self._instances[cls]

        instance = self._create_instance(cls)
        self._instances[cls] = instance
        return instance

    def _create_instance(self, cls: type) -> Any:
        """Factory method to instantiate components based on their type."""
        try:
            if cls == AppSettings:
                return self._settings

            if cls == MT5Connector:
                connector_logger = LoggerFactory.get_logger(
                    f"{self._settings.logging.logger_name}.mt5"
                )
                return MT5Connector(self._settings.mt5, connector_logger)

            if cls == DataProvider:
                connector = self.get(MT5Connector)
                data_logger = LoggerFactory.get_logger(
                    f"{self._settings.logging.logger_name}.data"
                )
                return MT5DataProvider(connector, data_logger)

            # Fallback for other types if they are registered or’ can be instantiated
            if hasattr(cls, "__init__"):
                return cls()

            raise TypeError(f"No provider registered for type {cls}")

        except Exception as e:
            self._logger.exception("Failed to create instance of %s", cls)
            raise RuntimeError(f"Could not instantiate {cls}") from e

    def clear(self) -> None:
        """Clear all managed instances."""
        self._instances.clear()
