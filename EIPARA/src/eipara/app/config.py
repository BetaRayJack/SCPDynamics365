"""Application paths and environment-backed configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from eipara import __file__ as package_file


@dataclass(frozen=True)
class AppConfig:
    """Filesystem locations required by the local application."""

    data_directory: Path

    @classmethod
    def from_environment(cls) -> AppConfig:
        """Resolve the writable application data directory."""
        configured_directory = os.environ.get("EIPARA_DATA_DIR")
        if configured_directory:
            data_directory = Path(configured_directory).expanduser()
        else:
            local_app_data = os.environ.get("LOCALAPPDATA")
            base_directory = (
                Path(local_app_data)
                if local_app_data
                else Path.home() / "AppData" / "Local"
            )
            data_directory = base_directory / "EIPARA"

        return cls(data_directory=data_directory)

    @property
    def database_path(self) -> Path:
        """Path to the local SQLite catalog."""
        return self.data_directory / "eipara.sqlite3"

    @property
    def error_log_path(self) -> Path:
        """Path to the rotating error log."""
        return self.data_directory / "logs" / "errors.log"

    @property
    def initial_level_path(self) -> Path:
        """Path to the bundled, intentionally incomplete Level 0 record."""
        package_root = Path(package_file).parent
        return package_root / "data" / "levels" / "0.json"
