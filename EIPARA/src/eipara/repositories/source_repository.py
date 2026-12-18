"""SQLite persistence for documentary sources."""

from __future__ import annotations

import sqlite3

from eipara.database.manager import DatabaseManager
from eipara.domain.models import DocumentSource, VerificationStatus


class SourceRepository:
    """Manage source records and their links to level dossiers."""

    def __init__(self, database: DatabaseManager) -> None:
        self._database = database

    def add(self, source: DocumentSource) -> None:
        """Insert a documentary source using a parameterized statement."""
        with self._database.connection() as connection:
            connection.execute(
                """
                INSERT INTO document_sources (
                    id, title, url, author, license, attribution, consulted_on,
                    verification_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    source.id,
                    source.title,
                    source.url,
                    source.author,
                    source.license,
                    source.attribution,
                    source.consulted_on,
                    source.verification_status.value,
                ),
            )

    def link_to_level(
        self, level_id: str, source_id: str, relationship: str = "reference"
    ) -> None:
        """Associate a source with a level; missing records raise a database error."""
        with self._database.connection() as connection:
            connection.execute(
                """
                INSERT INTO level_sources (level_id, source_id, relationship)
                VALUES (?, ?, ?)
                """,
                (level_id, source_id, relationship),
            )

    def list_all(self) -> list[DocumentSource]:
        """Return source records in stable identifier order."""
        with self._database.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM document_sources ORDER BY id"
            ).fetchall()
        return [self._from_row(row) for row in rows]

    def list_for_level(self, level_id: str) -> list[DocumentSource]:
        """Return sources linked to one level."""
        with self._database.connection() as connection:
            rows = connection.execute(
                """
                SELECT source.*
                FROM document_sources AS source
                JOIN level_sources AS link ON link.source_id = source.id
                WHERE link.level_id = ?
                ORDER BY source.id
                """,
                (level_id,),
            ).fetchall()
        return [self._from_row(row) for row in rows]

    @staticmethod
    def _from_row(row: sqlite3.Row) -> DocumentSource:
        return DocumentSource(
            id=row["id"],
            title=row["title"],
            url=row["url"],
            author=row["author"],
            license=row["license"],
            attribution=row["attribution"],
            consulted_on=row["consulted_on"],
            verification_status=VerificationStatus(row["verification_status"]),
        )
