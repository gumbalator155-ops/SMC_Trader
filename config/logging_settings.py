"""Application logging settings."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from enum import Enum

class LogLevel(str, Enum):
    """Supported application logging levels."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

    @classmethod
    def from_value(cls, value: str, default: "LogLevel" | None = None) -> "LogLevel":
        """Return a log level enum from a string value."""
        fallback = cls.INFO if default is None else default
        try:
            normalized_value = value.strip().upper()
            for level in cls:
                if level.value == normalized_value:
                    return level
            logging.getLogger(__name__).warning(
                "Unsupported log level '%s'. Default '%s' is used.",
                value,
                fallback.value,
            )
            return fallback
        except Exception:
            logging.getLogger(__name__).exception(
                "Failed to parse log level. Default '%s' is used.",
                fallback.value,
            )
            return fallback

@dataclass(frozen=True, slots=True)
class LoggingSettings:
    """Application logging settings."""

    logger_name: str = "smc_trader"
    level: LogLevel = LogLevel.INFO
    file_name: str = "smc_trader.log"
    message_format: str = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    max_bytes: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5
