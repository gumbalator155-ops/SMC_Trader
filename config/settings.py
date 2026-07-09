"""Root settings for the SMC Trader application."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping

from config.mt5_settings import MT5Settings, TimeFrame
from config.risk_settings import RiskSettings
from config.path_settings import PathSettings
from config.logging_settings import LoggingSettings, LogLevel


@dataclass(frozen=True, slots=True)
class AppSettings:
    """Root settings object for the SMC Trader application."""

    mt5: MT5Settings = field(default_factory=MT5Settings)
    risk: RiskSettings = field(default_factory=RiskSettings)
    paths: PathSettings = field(default_factory=PathSettings.default)
    logging: LoggingSettings = field(default_factory=LoggingSettings)

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> "AppSettings":
        """Create settings from environment variables with safe defaults."""
        try:
            source = os.environ if environ is None else environ
            default_paths = PathSettings.default()
            logging_settings = LoggingSettings(
                logger_name=_get_string(
                    source,
                    "SMC_LOGGER_NAME",
                    LoggingSettings().logger_name,
                ),
                level=LogLevel.from_value(
                    _get_string(source, "SMC_LOG_LEVEL", LoggingSettings().level.value)
                ),
                file_name=_get_string(
                    source,
                    "SMC_LOG_FILE",
                    LoggingSettings().file_name,
                ),
            )
            return cls(
                mt5=MT5Settings(
                    login=_get_optional_int(source, "SMC_MT5_LOGIN"),
                    password=_get_optional_string(source, "SMC_MT5_PASSWORD"),
                    server=_get_optional_string(source, "SMC_MT5_SERVER"),
                    symbol=_get_string(source, "SMC_MT5_SYMBOL", MT5Settings().symbol),
                    timeframe=TimeFrame.from_value(
                        _get_string(
                            source,
                            "SMC_MT5_TIMEFRAME",
                            MT5Settings().timeframe.value,
                        )
                    ),
                    rates_count=_get_int(
                        source,
                        "SMC_MT5_RATES_COUNT",
                        MT5Settings().rates_count,
                    ),
                    rates_start_position=_get_int(
                        source,
                        "SMC_MT5_RATES_START_POSITION",
                        MT5Settings().rates_start_position,
                    ),
                    connection_timeout_ms=_get_int(
                        source,
                        "SMC_MT5_TIMEOUT_MS",
                        MT5Settings().connection_timeout_ms,
                    ),
                ),
                risk=RiskSettings(
                    risk_per_trade=_get_float(
                        source,
                        "SMC_RISK_PER_TRADE",
                        RiskSettings().risk_per_trade,
                    ),
                    magic_number=_get_int(
                        source,
                        "SMC_MAGIC_NUMBER",
                        RiskSettings().magic_number,
                    ),
                ),
                paths=PathSettings(
                    project_root=_get_path(
                        source,
                        "SMC_PROJECT_ROOT",
                        default_paths.project_root,
                    ),
                    logs_dir=_get_path(source, "SMC_LOGS_DIR", default_paths.logs_dir),
                    data_dir=_get_path(source, "SMC_DATA_DIR", default_paths.data_dir),
                ),
                logging=logging_settings,
            )
        except Exception:
            logging.getLogger(__name__).exception(
                "Failed to load settings from environment. Defaults are used."
            )
            return cls()

    def validate(self) -> bool:
        """Validate configuration values required by the infrastructure stage."""
        try:
            if not self.mt5.symbol.strip():
                logging.getLogger(__name__).error("MT5 symbol cannot be empty.")
                return False
            if self.mt5.rates_count <= 0:
                logging.getLogger(__name__).error("MT5 rates count must be positive.")
                return False
            if self.mt5.connection_timeout_ms <= 0:
                logging.getLogger(__name__).error("MT5 timeout must be positive.")
                return False
            if not 0 < self.risk.risk_per_trade <= 1:
                logging.getLogger(__name__).error("Risk per trade must be between 0 and 1.")
                return False
            if self.risk.magic_number <= 0:
                logging.getLogger(__name__).error("Magic number must be positive.")
                return False
            return True
        except Exception:
            logging.getLogger(__name__).exception("Failed to validate settings.")
            return False


def _get_optional_string(environ: Mapping[str, str], key: str) -> str | None:
    """Return a stripped optional string from environment variables."""
    try:
        raw_value = environ.get(key)
        if raw_value is None or not raw_value.strip():
            return None
        return raw_value.strip()
    except Exception:
        logging.getLogger(__name__).exception("Failed to read optional string '%s'.", key)
        return None


def _get_string(environ: Mapping[str, str], key: str, default: str) -> str:
    """Return a stripped string from environment variables."""
    try:
        raw_value = environ.get(key)
        if raw_value is None or not raw_value.strip():
            return default
        return raw_value.strip()
    except Exception:
        logging.getLogger(__name__).exception("Failed to read string '%s'.", key)
        return default


def _get_optional_int(environ: Mapping[str, str], key: str) -> int | None:
    """Return an optional integer from environment variables."""
    try:
        raw_value = environ.get(key)
        if raw_value is None or not raw_value.strip():
            return None
        return int(raw_value.strip())
    except (TypeError, ValueError):
        logging.getLogger(__name__).exception("Failed to parse optional integer '%s'.", key)
        return None
    except Exception:
        logging.getLogger(__name__).exception("Failed to read optional integer '%s'.", key)
        return None


def _get_int(environ: Mapping[str, str], key: str, default: int) -> int:
    """Return an integer from environment variables."""
    try:
        raw_value = environ.get(key)
        if raw_value is None or not raw_value.strip():
            return default
        return int(raw_value.strip())
    except (TypeError, ValueError):
        logging.getLogger(__name__).exception(
            "Failed to parse integer '%s'. Default '%s' is used.",
            key,
            default,
        )
        return default
    except Exception:
        logging.getLogger(__name__).exception("Failed to read integer '%s'.", key)
        return default


def _get_float(environ: Mapping[str, str], key: str, default: float) -> float:
    """Return a float from environment variables."""
    try:
        raw_value = environ.get(key)
        if raw_value is None or not raw_value.strip():
            return default
        return float(raw_value.strip())
    except (TypeError, ValueError):
        logging.getLogger(__name__).exception(
            "Failed to parse float '%s'. Default '%s' is used.",
            key,
            default,
        )
        return default
    except Exception:
        logging.getLogger(__name__).exception("Failed to read float '%s'.", key)
        return default


def _get_path(environ: Mapping[str, str], key: str, default: Path) -> Path:
    """Return a filesystem path from environment variables."""
    try:
        raw_value = environ.get(key)
        if raw_value is None or not raw_value.strip():
            return default
        return Path(raw_value.strip()).expanduser().resolve()
    except Exception:
        logging.getLogger(__name__).exception(
            "Failed to read path '%s'. Default '%s' is used.",
            key,
            default,
        )
        return default
