"""SQLite persistence for level dossiers."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import cast

from eipara.database.manager import DatabaseManager
from eipara.domain.models import (
    DocumentationStatus,
    LevelDossier,
    VerificationStatus,
)


class LevelRepository:
    """Read and import level dossiers without exposing SQL to the UI."""

    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def import_json_file(self, json_path: Path) -> LevelDossier:
        """Validate and upsert one JSON dossier."""
        with json_path.open("r", encoding="utf-8") as data_file:
            payload = json.load(data_file)
        if not isinstance(payload, dict):
            raise ValueError("A level JSON document must contain an object.")

        dossier = LevelDossier.from_mapping(cast(dict[str, object], payload))
        with self._database.connection() as connection:
            connection.execute(
                """
                INSERT INTO levels (
                    id, name, description, difficulty, environmental_conditions,
                    known_entities, known_resources, entry_conditions, exit_conditions,
                    documentation_status, verification_status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    description = excluded.description,
                    difficulty = excluded.difficulty,
                    environmental_conditions = excluded.environmental_conditions,
                    known_entities = excluded.known_entities,
                    known_resources = excluded.known_resources,
                    entry_conditions = excluded.entry_conditions,
                    exit_conditions = excluded.exit_conditions,
                    documentation_status = excluded.documentation_status,
                    verification_status = excluded.verification_status,
                    notes = excluded.notes
                """,
                self._values(dossier),
            )
        return dossier

    def list_levels(self) -> list[LevelDossier]:
        """Return all dossiers in stable identifier order."""
        with self._database.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM levels ORDER BY id"
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def get_level(self, level_id: str) -> LevelDossier | None:
        """Return one dossier, or None when the identifier is not registered."""
        with self._database.connection() as connection:
            row = connection.execute(
                "SELECT * FROM levels WHERE id = ?", (level_id,)
            ).fetchone()
        return self._from_row(row) if row is not None else None

    @staticmethod
    def _values(dossier: LevelDossier) -> tuple[object, ...]:
        return (
            dossier.id,
            dossier.name,
            dossier.description,
            dossier.difficulty,
            dossier.environmental_conditions,
            dossier.known_entities,
            dossier.known_resources,
            dossier.entry_conditions,
            dossier.exit_conditions,
            dossier.documentation_status.value,
            dossier.verification_status.value,
            dossier.notes,
        )

    @staticmethod
    def _from_row(row: sqlite3.Row) -> LevelDossier:
        return LevelDossier(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            difficulty=row["difficulty"],
            environmental_conditions=row["environmental_conditions"],
            known_entities=row["known_entities"],
            known_resources=row["known_resources"],
            entry_conditions=row["entry_conditions"],
            exit_conditions=row["exit_conditions"],
            documentation_status=DocumentationStatus(row["documentation_status"]),
            verification_status=VerificationStatus(row["verification_status"]),
            notes=row["notes"],
        )
