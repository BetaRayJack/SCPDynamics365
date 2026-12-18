"""Institutional Textual interface for the documentary catalog."""

from __future__ import annotations

import logging
import shlex
import sqlite3

from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Footer, Header, Input, RichLog, Static

from eipara.domain.models import (
    DocumentationStatus,
    LevelDossier,
    VerificationStatus,
)
from eipara.services.catalog_service import CatalogService

DOCUMENTATION_LABELS = {
    DocumentationStatus.INCOMPLETE: "Incompleto",
    DocumentationStatus.PARTIAL: "Parcial",
    DocumentationStatus.DOCUMENTED: "Documentado",
}
VERIFICATION_LABELS = {
    VerificationStatus.UNVERIFIED: "No verificado",
    VerificationStatus.PARTIALLY_VERIFIED: "Verificado parcialmente",
    VerificationStatus.VERIFIED: "Verificado",
}


class EiparaTerminal(App[None]):
    """A local, command-based interface to registered documentary data."""

    CSS_PATH = "theme.tcss"
    TITLE = "E.I.P.A.R.A. | Terminal de investigación"
    SUB_TITLE = "ACCESO LOCAL // REGISTRO DOCUMENTAL"

    BINDINGS = [
        ("ctrl+c", "quit", "Salir"),
    ]

    def __init__(self, catalog: CatalogService) -> None:
        super().__init__()
        self._catalog = catalog
        self._error_logger = logging.getLogger("eipara")
        self.last_output = ""

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical():
            yield Static(
                "E.I.P.A.R.A.  |  EXPEDIENTES DE INVESTIGACIÓN\n"
                "SISTEMA LOCAL // DATOS DOCUMENTALES",
                id="masthead",
            )
            yield RichLog(id="console", wrap=True, markup=False)
            yield Input(
                placeholder="Introduzca help para consultar los comandos",
                id="command",
            )
        yield Footer()

    def on_mount(self) -> None:
        self._write("SISTEMA DISPONIBLE // TERMINAL LOCAL")
        self._write("Escriba help para consultar los comandos.")
        self.query_one("#command", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        raw_command = event.value.strip()
        event.input.value = ""
        if not raw_command:
            return

        self._write(f"> {raw_command}")
        try:
            parts = shlex.split(raw_command)
        except ValueError as error:
            self._write(f"ERROR: Sintaxis no válida: {error}")
            return

        command, *arguments = parts
        try:
            should_exit = self._dispatch(command.casefold(), arguments)
        except sqlite3.Error:
            self._error_logger.exception("Terminal command failed: %s", command)
            self._write(
                "ERROR: No se pudo completar la consulta. "
                "Consulte el registro local de errores."
            )
            return

        if should_exit:
            self.exit()

    def _dispatch(self, command: str, arguments: list[str]) -> bool:
        if command in {"help", "ayuda"}:
            if arguments:
                self._write("Uso: help")
                return False
            self._write(
                "COMANDOS DISPONIBLES\n"
                "  help       Mostrar esta ayuda\n"
                "  levels     Enumerar niveles registrados\n"
                "  level <id> Consultar un expediente\n"
                "  sources    Enumerar fuentes documentales\n"
                "  exit       Cerrar la terminal"
            )
            return False

        if command == "levels":
            if arguments:
                self._write("Uso: levels")
                return False
            levels = self._catalog.list_levels()
            if not levels:
                self._write("No hay niveles registrados.")
                return False
            self._write(
                "NIVELES REGISTRADOS\n"
                + "\n".join(
                    f"  {level.id:>4} | {level.name} | "
                    f"{VERIFICATION_LABELS[level.verification_status]}"
                    for level in levels
                )
            )
            return False

        if command == "level":
            if len(arguments) != 1:
                self._write("Uso: level <id>")
                return False
            catalog_entry = self._catalog.get_level(arguments[0])
            if catalog_entry is None:
                self._write(f"No existe un expediente registrado para '{arguments[0]}'.")
                return False
            self._write_dossier(catalog_entry.dossier, len(catalog_entry.sources))
            return False

        if command == "sources":
            if arguments:
                self._write("Uso: sources")
                return False
            sources = self._catalog.list_sources()
            if not sources:
                self._write("No hay fuentes documentales registradas.")
                return False
            self._write(
                "FUENTES DOCUMENTALES\n"
                + "\n".join(
                    f"  {source.id} | {source.title} | {source.url}"
                    for source in sources
                )
            )
            return False

        if command in {"exit", "salir"}:
            if arguments:
                self._write("Uso: exit")
                return False
            self._write("CERRANDO TERMINAL.")
            return True

        self._write(
            f"Comando desconocido: {command}. Escriba help para ver las opciones."
        )
        return False

    def _write_dossier(self, dossier: LevelDossier, source_count: int) -> None:
        fields = (
            ("ID", dossier.id),
            ("Nombre", dossier.name),
            ("Descripción", dossier.description),
            ("Dificultad", dossier.difficulty),
            ("Condiciones ambientales", dossier.environmental_conditions),
            ("Entidades conocidas", dossier.known_entities),
            ("Recursos conocidos", dossier.known_resources),
            ("Condiciones de entrada", dossier.entry_conditions),
            ("Condiciones de salida", dossier.exit_conditions),
            ("Estado documental", DOCUMENTATION_LABELS[dossier.documentation_status]),
            ("Verificación", VERIFICATION_LABELS[dossier.verification_status]),
            ("Fuentes vinculadas", str(source_count)),
            ("Notas", dossier.notes),
        )
        self._write(
            f"EXPEDIENTE // NIVEL {dossier.id}\n"
            + "\n".join(
                f"  {label}: {value if value is not None else '[SIN DATOS]'}"
                for label, value in fields
            )
        )

    def _write(self, message: str) -> None:
        self.last_output = message
        self.query_one("#console", RichLog).write(Text(message))
