"""Shared isolated fixtures for catalog tests."""

from pathlib import Path

import pytest

from eipara.database.manager import DatabaseManager


@pytest.fixture
def database_manager(tmp_path: Path) -> DatabaseManager:
    """Initialize an isolated SQLite database for one test."""
    manager = DatabaseManager(tmp_path / "eipara.sqlite3")
    manager.initialize()
    return manager
