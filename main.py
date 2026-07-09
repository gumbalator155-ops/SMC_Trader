"""Entry point for the SMC Trader application."""

from __future__ import annotations

import logging

from src.core import Application, ExitCode


def main() -> int:
    """Start SMC Trader and return an operating-system friendly exit code."""
    try:
        application = Application.create()
        return application.run()
    except Exception:
        logging.basicConfig(level=logging.INFO)
        logging.getLogger("smc_trader").exception("Fatal error before application startup.")
        return ExitCode.APPLICATION_ERROR.value


if __name__ == "__main__":
    raise SystemExit(main())
