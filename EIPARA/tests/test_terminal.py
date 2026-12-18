"""Tests for command handling in the Textual terminal."""

from pathlib import Path

import pytest

from eipara.app.config import AppConfig
from eipara.__main__ import create_app


@pytest.mark.asyncio
async def test_terminal_lists_and_displays_seeded_level(
    tmp_path: Path
) -> None:
    app = create_app(AppConfig(data_directory=tmp_path / "app-data"))

    async with app.run_test() as pilot:
        await pilot.click("#command")
        await pilot.press("l", "e", "v", "e", "l", "s", "enter")
        assert "Nivel 0" in app.last_output

        await pilot.press("l", "e", "v", "e", "l", " ", "0", "enter")
        assert "EXPEDIENTE // NIVEL 0" in app.last_output
        assert "Verificación: No verificado" in app.last_output
        assert "[SIN DATOS]" in app.last_output


@pytest.mark.asyncio
async def test_terminal_rejects_unknown_commands(tmp_path: Path) -> None:
    app = create_app(AppConfig(data_directory=tmp_path / "app-data"))

    async with app.run_test() as pilot:
        await pilot.click("#command")
        await pilot.press("f", "o", "r", "m", "a", "t", "enter")
        assert "Comando desconocido" in app.last_output
