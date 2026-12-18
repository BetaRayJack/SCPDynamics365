"""Application entry point."""

from __future__ import annotations

import logging
import sqlite3
import sys

from eipara.app.config import AppConfig
from eipara.app.logging_setup import configure_error_logging
from eipara.database.manager import DatabaseManager
from eipara.repositories.level_repository import LevelRepository
from eipara.repositories.source_repository import SourceRepository
from eipara.services.catalog_service import CatalogService
from eipara.ui.terminal import EiparaTerminal


def create_app(config: AppConfig | None = None) -> EiparaTerminal:
    """Create the terminal and initialize its local catalog."""
    app_config = config or AppConfig.from_environment()
    manager = DatabaseManager(app_config.database_path)
    manager.initialize()

    level_repository = LevelRepository(manager)
    level_repository.import_json_file(app_config.initial_level_path)

    catalog = CatalogService(
        level_repository=level_repository,
        source_repository=SourceRepository(manager),
    )
    return EiparaTerminal(catalog)


def main() -> int:
    """Initialize and run E.I.P.A.R.A."""
    config = AppConfig.from_environment()
    logger = configure_error_logging(config.error_log_path)

    try:
        app = create_app(config)
    except (OSError, sqlite3.Error, ValueError):
        logger.exception("E.I.P.A.R.A. failed to initialize.")
        print(
            "ERROR: No se pudo inicializar E.I.P.A.R.A. "
            f"Consulta el registro: {config.error_log_path}",
            file=sys.stderr,
        )
        return 1

    app.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
