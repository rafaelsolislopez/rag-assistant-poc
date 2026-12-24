"""Tests unitarios del gestor automático de changelog."""

import pytest

from app.core.changelog import ChangelogManager

pytestmark = pytest.mark.unit


def test_record_inserts_entry_at_top(tmp_path) -> None:
    """El nuevo hito debe insertarse como el más reciente y persistirse."""
    path = tmp_path / "CHANGELOGS.md"
    path.write_text("# Changelog\n\n## [0.1.0] — 2024-01-01\n\n### Fase 1\n- x\n", encoding="utf-8")

    mgr = ChangelogManager(path=path)
    updated = mgr.record("0.2.0", "Nuevo hito", ["- feat A", "- feat B"])

    assert "## [0.2.0]" in updated
    assert "- feat A" in updated
    assert updated.index("## [0.2.0]") < updated.index("## [0.1.0]")
    assert "## [0.2.0]" in path.read_text(encoding="utf-8")


def test_record_creates_file_when_missing(tmp_path) -> None:
    """Si el changelog no existe, debe crearse con la entrada."""
    path = tmp_path / "nuevo.md"
    updated = ChangelogManager(path=path).record("1.0.0", "Inicio", ["- init"])

    assert "## [1.0.0]" in updated
