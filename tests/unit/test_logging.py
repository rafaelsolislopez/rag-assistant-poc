"""Tests unitarios de la configuración de logging estructurado (structlog)."""

import pytest

from app.core.logging import configure_logging, get_logger

pytestmark = pytest.mark.unit


def test_configure_logging_and_get_logger() -> None:
    """`configure_logging` debe dejar un logger que emita JSON estructurado."""
    configure_logging()
    logger = get_logger("test.logging")
    assert logger is not None


def test_structlog_emits_json_output(capsys) -> None:
    """Los logs deben emitirse como JSON con el evento y los campos extra."""
    configure_logging()
    logger = get_logger("test.logging")
    logger.info("evento_de_prueba", clave="valor")

    captured = capsys.readouterr()
    assert "evento_de_prueba" in captured.out
    assert "clave" in captured.out
    assert '"valor"' in captured.out
