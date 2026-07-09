"""Tests for logging infrastructure."""

from __future__ import annotations

from pathlib import Path

from config.settings import LoggingSettings
from src.utils import LoggerFactory


def test_logger_writes_to_file(tmp_path: Path) -> None:
    """Configured logger should write messages to a log file."""
    settings = LoggingSettings(file_name="logger-test.log")
    logger = LoggerFactory.configure(settings, tmp_path)
    message = "Logger file output test message"

    logger.info(message)
    for handler in logger.handlers:
        handler.flush()

    log_file = tmp_path / settings.file_name
    assert log_file.exists()
    assert message in log_file.read_text(encoding="utf-8")
