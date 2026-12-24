"""Tests de integración del pipeline RAG completo (Fase 5/6).

Cubre el flujo end-to-end: ingesta de un documento en el vector store, consulta
al agente y verificación de que la respuesta está fundamentada en el documento
inyectado con sus fuentes/metadatos, así como la variante en streaming (SSE).
"""

import pytest

pytestmark = pytest.mark.integration

DOC_CONTENT = (
    "El informe anual de la empresa ACME indica que los ingresos totales "
    "crecieron un 42 por ciento durante el último trimestre, impulsados por "
    "el lanzamiento del nuevo producto estrella."
)


async def test_ingest_and_query_grounded(client) -> None:
    """Ingesta de un documento y consulta fundamentada con fuentes."""
    # a) Subida e ingesta del documento.
    files = {"file": ("informe.txt", DOC_CONTENT.encode("utf-8"), "text/plain")}
    ingest = await client.post("/api/v1/documents/ingest", files=files)

    assert ingest.status_code == 201
    ingest_body = ingest.json()
    assert ingest_body["status"] == "ok"
    assert ingest_body["filename"] == "informe.txt"
    assert ingest_body["chunks"] >= 1
    assert ingest_body["document_id"]

    # b) Consulta fundamentada en el documento inyectado.
    query = await client.post(
        "/api/v1/query",
        json={"question": "¿Cuánto crecieron los ingresos de ACME según el informe?"},
    )

    assert query.status_code == 200
    body = query.json()
    assert body["status"] == "ok"
    assert body["answer"]
    assert "ACME" in body["answer"], "la respuesta no está fundamentada en el documento"

    # La respuesta debe exponer las fuentes con sus metadatos.
    assert body["sources"], "no se recuperaron fuentes"
    source_filenames = {s["metadata"]["filename"] for s in body["sources"]}
    assert "informe.txt" in source_filenames
    for source in body["sources"]:
        assert "id" in source
        assert "score" in source
        assert "metadata" in source


async def test_query_streaming(client) -> None:
    """La consulta con `stream=True` debe devolver una respuesta text/event-stream."""
    files = {"file": ("doc.txt", b"contenido de prueba del pipeline RAG", "text/plain")}
    await client.post("/api/v1/documents/ingest", files=files)

    response = await client.post(
        "/api/v1/query",
        json={"question": "contenido", "stream": True},
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    body = response.text
    assert "data:" in body
    assert "[DONE]" in body
