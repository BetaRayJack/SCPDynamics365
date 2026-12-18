"""Read-only catalog operations consumed by the terminal."""

from __future__ import annotations

from dataclasses import dataclass

from eipara.domain.models import DocumentSource, LevelDossier
from eipara.repositories.level_repository import LevelRepository
from eipara.repositories.source_repository import SourceRepository


@dataclass(frozen=True)
class LevelCatalogEntry:
    """A level dossier and the sources currently associated with it."""

    dossier: LevelDossier
    sources: tuple[DocumentSource, ...]


class CatalogService:
    """Coordinate catalog reads without giving the UI database access."""

    def __init__(
        self,
        level_repository: LevelRepository,
        source_repository: SourceRepository,
    ) -> None:
        self._level_repository = level_repository
        self._source_repository = source_repository

    def list_levels(self) -> list[LevelDossier]:
        """Return registered level dossiers."""
        return self._level_repository.list_levels()

    def get_level(self, level_id: str) -> LevelCatalogEntry | None:
        """Return one dossier with its sources, if the level exists."""
        dossier = self._level_repository.get_level(level_id)
        if dossier is None:
            return None
        sources = self._source_repository.list_for_level(level_id)
        return LevelCatalogEntry(dossier, tuple(sources))

    def list_sources(self) -> list[DocumentSource]:
        """Return all registered documentary sources."""
        return self._source_repository.list_all()
