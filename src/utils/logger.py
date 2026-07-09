"""Logging utilities for the SMC Trader application."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from dataclasses import dataclass
from pathlib import Path

from config.settings import LogLevel, LoggingSettings


@dataclass(frozen=True, slots=True)
class LoggerFactory:
    """Factory that configures and returns application loggers."""

    @staticmethod
    def configure(settings: LoggingSettings, logs_dir: Path) -> logging.Logger:
        """Configure console and file logging for the application."""
        logger = logging.getLogger(settings.logger_name)
        try:
            logs_dir.mkdir(parents=True, exist_ok=True)
            level = LoggerFactory._resolve_level(settings.level)
            LoggerFactory._clear_handlers(logger)

            logger.setLevel(level)
            logger.propagate = False

            formatter = logging.Formatter(
                fmt=settings.message_format,
                datefmt=settings.date_format,
            )
            console_handler = logging.StreamHandler()
            console_handler.setLevel(level)
            console_handler.setFormatter(formatter)

            file_handler = RotatingFileHandler(
                logs_dir / settings.file_name,
                maxBytes=settings.max_bytes,
                backupCount=settings.backup_count,
                encoding="utf-8",
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)

            logger.addHandler(console_handler)
            logger.addHandler(file_handler)
            logger.debug("Logger has been configured.")
            return logger
        except Exception:
            logging.basicConfig(level=logging.INFO)
            logger.exception("Failed to configure logger.")
            return logger

    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """Return a logger by name with safe fallback handling."""
        try:
            return logging.getLogger(name)
        except Exception:
            logging.basicConfig(level=logging.INFO)
            fallback_logger = logging.getLogger("smc_trader")
            fallback_logger.exception("Failed to get logger '%s'.", name)
            return fallback_logger

    @staticmethod
    def _resolve_level(level: LogLevel) -> int:
        """Resolve a typed log level to the standard logging integer value."""
        try:
            return int(getattr(logging, level.value))
        except Exception:
            logging.getLogger(__name__).exception(
                "Failed to resolve log level '%s'. INFO is used.",
                level,
            )
            return logging.INFO

    @staticmethod
    def _clear_handlers(logger: logging.Logger) -> None:
        """Remove existing handlers to prevent duplicated log records."""
        try:
            for handler in list(logger.handlers):
                logger.removeHandler(handler)
                handler.close()
        except Exception:
            logging.getLogger(__name__).exception("Failed to clear logger handlers.")
