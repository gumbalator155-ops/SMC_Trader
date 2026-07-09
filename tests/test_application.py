"""Tests for the application lifecycle."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from config.settings import AppSettings, LoggingSettings, PathSettings
from src.core.application import Application, ExitCode
from src.core.container import Container
from src.utils import LoggerFactory


@dataclass(slots=True)
class FakeConnector:
    """Test connector that simulates a healthy terminal lifecycle."""

    initialized: bool = False
    shutdown_called: bool = False

    def initialize(self) -> bool:
        """Simulate successful connector initialization."""
        self.initialized = True
        return True

    def check_connection(self) -> bool:
        """Simulate a successful connection health check."""
        return self.initialized

    def shutdown(self) -> bool:
        """Simulate connector shutdown."""
        self.shutdown_called = True
        self.initialized = False
        return True


def _make_settings(tmp_path: Path) -> AppSettings:
    """Build isolated settings for application tests."""
    return AppSettings(
        paths=PathSettings(
            project_root=tmp_path,
            logs_dir=tmp_path / "logs",
            data_dir=tmp_path / "data",
        ),
        logging=LoggingSettings(file_name="application-test.log"),
    )


def test_application_run_successful_infrastructure_cycle(tmp_path: Path) -> None:
    """Application should start, check MT5 and shutdown cleanly."""
    settings = _make_settings(tmp_path)
    logger = LoggerFactory.configure(settings.logging, settings.paths.logs_dir)
    connector = FakeConnector()
    container = Container(settings)
    application = Application(
        settings=settings,
        logger=logger,
        connector=connector,
        container=container,
    )

    exit_code = application.run()

    assert exit_code == ExitCode.SUCCESS.value
    assert connector.shutdown_called is True
