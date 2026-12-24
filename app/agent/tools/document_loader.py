"""Carga y fragmentación de documentos (PDF/TXT/MD).

Proporciona funciones para extraer texto plano de archivos PDF/TXT/MD y aplicar
fragmentación inteligente (~500 tokens con solape de 50) para la ingesta.
"""

from __future__ import annotations

import io

DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 50


def load_document(content: str | bytes, filename: str) -> str:
    """Extrae el texto plano de un documento según su extensión."""
    if filename.lower().endswith(".pdf"):
        return extract_text_from_pdf(content)
    if isinstance(content, bytes):
        return content.decode("utf-8", errors="replace")
    return content


def extract_text_from_pdf(data: str | bytes) -> str:
    """Extrae el texto de un PDF usando `pypdf` (carga perezosa)."""
    try:
        from pypdf import PdfReader

        raw = data if isinstance(data, bytes) else data.encode("utf-8")
        reader = PdfReader(io.BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        return ""


def chunk_text(text: str, chunk_size: int = DEFAULT_CHUNK_SIZE, overlap: int = DEFAULT_CHUNK_OVERLAP) -> list[str]:
    """Fragmenta un texto en trozos de ~`chunk_size` tokens con solape `overlap`.

    La aproximación de token es por palabra (split por espacios). Se garantiza que
    el solape entre trozos consecutivos no los solape por completo.
    """
    if overlap < 0:
        raise ValueError("overlap no puede ser negativo")
    if overlap >= chunk_size:
        raise ValueError("overlap debe ser menor que chunk_size")

    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    step = chunk_size - overlap
    start = 0
    while start < len(words):
        chunks.append(" ".join(words[start : start + chunk_size]))
        if start + chunk_size >= len(words):
            break
        start += step
    return chunks
