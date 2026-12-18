"""Tests for schema initialization, JSON import, and source persistence."""

from pathlib import Path
import sqlite3

import pytest

from eipara.domain.models import DocumentSource, VerificationStatus
from eipara.repositories.level_repository import LevelRepository
from eipara.repositories.source_repository import SourceRepository
from eipara.services.catalog_service import CatalogService


def test_imports_unverified_level_without_inventing_details(
    database_manager, tmp_path: Path
) -> None:
    level_json = tmp_path / "level.json"
    level_json.write_text(
        """
        {
          "id": "0",
          "name": "Nivel 0",
          "description": null,
          "difficulty": null,
          "environmental_conditions": null,
          "known_entities": null,
          "known_resources": null,
          "entry_conditions": null,
          "exit_conditions": null,
          "documentation_status": "incomplete",
          "verification_status": "unverified",
          "notes": "Sin fuente verificada."
        }
        """,
        encoding="utf-8",
    )
    levels = LevelRepository(database_manager)

    imported = levels.import_json_file(level_json)
    loaded = levels.get_level("0")

    assert imported == loaded
    assert loaded is not None
    assert loaded.description is None
    assert loaded.verification_status is VerificationStatus.UNVERIFIED


def test_source_is_linked_and_returned_with_level(
    database_manager, tmp_path: Path
) -> None:
    level_json = tmp_path / "level.json"
    level_json.write_text(
        '{"id": "1", "name": "Nivel de prueba"}',
        encoding="utf-8",
    )
    level_repository = LevelRepository(database_manager)
    level_repository.import_json_file(level_json)
    source_repository = SourceRepository(database_manager)
    source = DocumentSource(
        id="source-1",
        title="Expediente documentado",
        url="https://example.invalid/level",
        author="Equipo de investigación",
        license=None,
        attribution=None,
        consulted_on="2026-12-18",
        verification_status=VerificationStatus.VERIFIED,
    )

    source_repository.add(source)
    source_repository.link_to_level("1", source.id, "supports")
    catalog = CatalogService(level_repository, source_repository)
    entry = catalog.get_level("1")

    assert entry is not None
    assert entry.sources == (source,)
    assert catalog.list_sources() == [source]


def test_rejects_source_link_to_missing_level(database_manager) -> None:
    source_repository = SourceRepository(database_manager)

    with pytest.raises(sqlite3.IntegrityError):
        source_repository.link_to_level("missing", "missing-source")


def test_database_schema_initialization_is_repeatable(database_manager) -> None:
    database_manager.initialize()

    with database_manager.connection() as connection:
        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    assert {"levels", "document_sources", "level_sources"} <= tables
