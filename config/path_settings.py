"""Filesystem paths used by the application."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True, slots=True)
class PathSettings:
    """Filesystem paths used by the application."""

    project_root: Path
    logs_dir: Path
    data_dir: Path

    @classmethod
    def default(cls) -> "PathSettings":
        """Build default project paths relative to this repository."""
        try:
            # Assuming this file is in config/settings.py, project root is 2 levels up
            project_root = Path(__file__).resolve().parents[1]
            return cls(
                project_root=project_root,
                logs_dir=project_root / "logs",
                data_dir=project_root / "data",
            )
        except Exception:
            logging.getLogger(__name__).exception(
                "Failed to build default paths. Current working directory is used."
            )
            project_root = Path.cwd()
            return cls(
                project_root=project_root,
                logs_dir=project_root / "logs",
                data_dir=project_root / "data",
            )
