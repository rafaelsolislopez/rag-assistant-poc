"""Registro automático de hitos y versiones en `CHANGELOGS.md`.

Permite registrar de forma programática las versiones e hitos completados,
manteniendo el changelog alineado con el código y los tests.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from app.core.constants import CHANGELOG_FILE


class ChangelogManager:
    """Gestiona la inserción de nuevas entradas en el changelog."""

    def __init__(self, path: Path | str | None = None) -> None:
        self._path = Path(path) if path is not None else Path(CHANGELOG_FILE)

    def record(self, version: str, title: str, changes: list[str]) -> str:
        """Registra un nuevo hito y devuelve el contenido actualizado."""
        entry = self._build_entry(version, title, changes)
        current = self._read()
        updated = self._insert(current, entry)
        self._path.write_text(updated, encoding="utf-8")
        return updated

    @staticmethod
    def _build_entry(version: str, title: str, changes: list[str]) -> str:
        lines = [f"## [{version}] — {date.today().isoformat()}", "", f"### {title}", ""]
        for change in changes:
            lines.append(f"- {change}")
        return "\n".join(lines) + "\n\n"

    def _read(self) -> str:
        if self._path.exists():
            return self._path.read_text(encoding="utf-8")
        return "# Changelog\n\n"

    @staticmethod
    def _insert(current: str, entry: str) -> str:
        """Inserta la nueva entrada como la más reciente (antes del primer `## `)."""
        marker = "\n## "
        idx = current.find(marker)
        if idx == -1:
            return current.rstrip() + "\n\n" + entry
        return current[:idx] + "\n" + entry + current[idx + 1 :]
