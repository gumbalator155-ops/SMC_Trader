"""Tests for the process entry point."""

from __future__ import annotations

from dataclasses import dataclass

from pytest import MonkeyPatch

import main as entrypoint
from src.core.application import ExitCode


@dataclass(slots=True)
class FakeApplication:
    """Minimal fake application for entry-point tests."""

    def run(self) -> int:
        """Return a successful exit code."""
        return ExitCode.SUCCESS.value


def _create_fake_application() -> FakeApplication:
    """Create a fake application for monkeypatching."""
    return FakeApplication()


def test_main_returns_application_exit_code(monkeypatch: MonkeyPatch) -> None:
    """main() should return the exit code produced by Application.run()."""
    monkeypatch.setattr(
        entrypoint.Application,
        "create",
        staticmethod(_create_fake_application),
    )

    assert entrypoint.main() == ExitCode.SUCCESS.value
