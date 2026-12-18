"""Typed catalog models and JSON boundary validation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Mapping


class DocumentationStatus(StrEnum):
    """Completeness of the available level documentation."""

    INCOMPLETE = "incomplete"
    PARTIAL = "partial"
    DOCUMENTED = "documented"


class VerificationStatus(StrEnum):
    """Verification state of a level or documentary source."""

    UNVERIFIED = "unverified"
    PARTIALLY_VERIFIED = "partially_verified"
    VERIFIED = "verified"


LEVEL_FIELDS = {
    "id",
    "name",
    "description",
    "difficulty",
    "environmental_conditions",
    "known_entities",
    "known_resources",
    "entry_conditions",
    "exit_conditions",
    "documentation_status",
    "verification_status",
    "notes",
}


def _required_string(values: Mapping[str, object], key: str) -> str:
    value = values.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Level field '{key}' must be a non-empty string.")
    return value.strip()


def _optional_string(values: Mapping[str, object], key: str) -> str | None:
    value = values.get(key)
    if value is not None and not isinstance(value, str):
        raise ValueError(f"Level field '{key}' must be a string or null.")
    return value


@dataclass(frozen=True)
class LevelDossier:
    """Documentary record for one level; unknown details remain null."""

    id: str
    name: str
    description: str | None
    difficulty: str | None
    environmental_conditions: str | None
    known_entities: str | None
    known_resources: str | None
    entry_conditions: str | None
    exit_conditions: str | None
    documentation_status: DocumentationStatus
    verification_status: VerificationStatus
    notes: str | None

    @classmethod
    def from_mapping(cls, values: Mapping[str, object]) -> LevelDossier:
        """Validate and construct a dossier from a JSON object."""
        unknown_fields = set(values) - LEVEL_FIELDS
        if unknown_fields:
            raise ValueError(
                "Unsupported level fields: " + ", ".join(sorted(unknown_fields))
            )

        documentation_value = values.get(
            "documentation_status", DocumentationStatus.INCOMPLETE
        )
        verification_value = values.get(
            "verification_status", VerificationStatus.UNVERIFIED
        )
        if not isinstance(documentation_value, str):
            raise ValueError("Level field 'documentation_status' must be a string.")
        if not isinstance(verification_value, str):
            raise ValueError("Level field 'verification_status' must be a string.")

        try:
            documentation_status = DocumentationStatus(
                documentation_value
            )
            verification_status = VerificationStatus(
                verification_value
            )
        except ValueError as error:
            raise ValueError(f"Invalid level status: {error}") from error

        return cls(
            id=_required_string(values, "id"),
            name=_required_string(values, "name"),
            description=_optional_string(values, "description"),
            difficulty=_optional_string(values, "difficulty"),
            environmental_conditions=_optional_string(
                values, "environmental_conditions"
            ),
            known_entities=_optional_string(values, "known_entities"),
            known_resources=_optional_string(values, "known_resources"),
            entry_conditions=_optional_string(values, "entry_conditions"),
            exit_conditions=_optional_string(values, "exit_conditions"),
            documentation_status=documentation_status,
            verification_status=verification_status,
            notes=_optional_string(values, "notes"),
        )


@dataclass(frozen=True)
class DocumentSource:
    """Bibliographic record used to verify a documentary claim."""

    id: str
    title: str
    url: str
    author: str | None
    license: str | None
    attribution: str | None
    consulted_on: str | None
    verification_status: VerificationStatus
