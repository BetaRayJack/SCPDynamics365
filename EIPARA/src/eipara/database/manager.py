"""SQLite connection lifecycle and initial schema setup."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from importlib.resources import files
from pathlib import Path
from typing import Iterator


class DatabaseManager:
    """Create connections to the local E.I.P.A.R.A. database."""

    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Yield a foreign-key-enabled connection and always close it."""
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def initialize(self) -> None:
        """Create the initial catalog schema if it does not exist."""
        schema = files("eipara.database").joinpath("schema.sql").read_text(
            encoding="utf-8"
        )
        with self.connection() as connection:
            connection.executescript(schema)
