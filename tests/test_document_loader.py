"""Tests unitarios del cargador y fragmentador de documentos."""

import pytest

from app.agent.tools.document_loader import chunk_text, load_document

pytestmark = pytest.mark.unit


def test_chunk_text_splits_by_tokens() -> None:
    """Un texto largo debe fragmentarse en trozos de ~chunk_size con solape."""
    text = " ".join(f"palabra{i}" for i in range(1200))
    chunks = chunk_text(text, chunk_size=500, overlap=50)

    assert len(chunks) == 3
    assert chunks[0].split()[0] == "palabra0"
    assert chunks[1].split()[0] == "palabra450"  # solape de 50 (step = 500 - 50)


def test_chunk_text_empty() -> None:
    """El texto vacío o en blanco no produce fragmentos."""
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_chunk_text_single_short_document() -> None:
    """Un texto corto produce un único fragmento."""
    chunks = chunk_text("hola mundo")
    assert chunks == ["hola mundo"]


def test_chunk_text_invalid_overlap() -> None:
    """Un solape >= chunk_size debe fallar."""
    with pytest.raises(ValueError):
        chunk_text("a b c", chunk_size=10, overlap=10)


def test_load_document_txt() -> None:
    """Los .txt se decodifican como UTF-8."""
    assert load_document("hola mundo".encode("utf-8"), "doc.txt") == "hola mundo"


def test_load_document_md() -> None:
    """Los .md se tratan como texto plano."""
    assert load_document("# Título\nTexto", "doc.md") == "# Título\nTexto"


def test_load_document_pdf_without_backend_returns_empty() -> None:
    """Sin `pypdf`, la extracción de un PDF no debe lanzar excepciones."""
    assert load_document(b"%PDF-1.4 fake", "doc.pdf") == ""
