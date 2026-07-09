"""Application lifecycle management for SMC Trader."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from config.settings import AppSettings
from src.core.container import Container
from src.data.interfaces import DataProvider
from src.mt5.connector import MT5Connector
from src.utils import LoggerFactory


class ExitCode(Enum):
    """Process exit codes returned by the application."""

    SUCCESS = 0
    APPLICATION_ERROR = 1
    MT5_CONNECTION_FAILED = 2
    CONFIGURATION_ERROR = 3


class TerminalConnector(Protocol):
    """Protocol for terminal connectors managed by the application."""

    def initialize(self) -> bool:
        """Initialize terminal connection."""

    def check_connection(self) -> bool:
        """Check terminal connection health."""

    def shutdown(self) -> bool:
        """Shutdown terminal connection."""


@dataclass(slots=True)
class Application:
    """Root application object that controls startup and shutdown."""

    settings: AppSettings
    logger: logging.Logger
    connector: MT5Connector
    container: Container

    @classmethod
    def create(cls, settings: AppSettings | None = None) -> "Application":
        """Create an application instance with configured dependencies."""
        try:
            app_settings = settings or AppSettings.from_env()
            logger = LoggerFactory.configure(
                app_settings.logging,
                app_settings.paths.logs_dir,
            )
            container = Container(app_settings)
            connector = container.get(MT5Connector)
            
            return cls(
                settings=app_settings,
                logger=logger,
                connector=connector,
                container=container,
            )
        except Exception:
            logging.basicConfig(level=logging.INFO)
            fallback_logger = logging.getLogger("smc_trader")
            fallback_logger.exception("Failed to create application.")
            fallback_settings = settings or AppSettings()
            container = Container(fallback_settings)
            return cls(
                settings=fallback_settings,
                logger=fallback_logger,
                connector=container.get(MT5Connector),
                container=container,
            )

    def run(self) -> int:
        """Run the infrastructure lifecycle without strategy or trading actions."""
        initialized = False
        try:
            self.logger.info("SMC Trader infrastructure startup begins.")
            if not self.settings.validate():
                self.logger.error("Application stopped because configuration is invalid.")
                return ExitCode.CONFIGURATION_ERROR.value

            initialized = self.connector.initialize()
            if not initialized:
                self.logger.error("Application stopped because MT5 initialization failed.")
                return ExitCode.MT5_CONNECTION_FAILED.value

            if not self.connector.check_connection():
                self.logger.error("Application stopped because MT5 connection check failed.")
                return ExitCode.MT5_CONNECTION_FAILED.value

            self.logger.info(
                "Infrastructure stage completed successfully. "
                "Strategy, market analysis and trading are disabled."
            )
            return ExitCode.SUCCESS.value
        except Exception:
            self.logger.exception("Unhandled application lifecycle error.")
            return ExitCode.APPLICATION_ERROR.value
        finally:
            self._shutdown_safely(initialized)
            self.logger.info("SMC Trader infrastructure shutdown completed.")

    def _shutdown_safely(self, initialized: bool) -> None:
        """Shutdown the terminal connector without breaking process exit."""
        try:
            if initialized and not self.connector.shutdown():
                self.logger.error("Application shutdown completed with MT5 errors.")
        except Exception:
            self.logger.exception("Unhandled error during application shutdown.")
