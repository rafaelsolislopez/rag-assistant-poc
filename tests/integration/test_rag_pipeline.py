"""Tests de integración del pipeline RAG completo (Fase 5/6).

Cubre el flujo end-to-end: ingesta de un documento en el vector store, consulta
al agente y verificación de que la respuesta está fundamentada en el documento
inyectado con sus fuentes/metadatos, así como la variante en streaming (SSE) y
el ranking semántico. Incluye un test específico de backend **ChromaDB** que se
activa automáticamente cuando `VECTOR_STORE_BACKEND=chroma` (entorno Docker).
"""

import os

import pytest

pytestmark = pytest.mark.integration

DOC_CONTENT = (
    "El informe anual de la empresa ACME indica que los ingresos totales "
    "crecieron un 42 por ciento durante el último trimestre, impulsados por "
    "el lanzamiento del nuevo producto estrella."
)

UNRELATED_CONTENT = (
    "El tiempo en la costa mediterránea durante el mes de junio fue soleado "
    "y caluroso, con temperaturas que superaron los treinta grados."
)

VECTOR_BACKEND = os.environ.get("VECTOR_STORE_BACKEND", "memory")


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


async def test_ingest_and_query_ranking_by_relevance(client) -> None:
    """El fragmento más relevante debe posicionarse primero en `sources`."""
    await client.post(
        "/api/v1/documents/ingest",
        files={"file": ("acme.txt", DOC_CONTENT.encode("utf-8"), "text/plain")},
    )
    await client.post(
        "/api/v1/documents/ingest",
        files={"file": ("tiempo.txt", UNRELATED_CONTENT.encode("utf-8"), "text/plain")},
    )

    response = await client.post(
        "/api/v1/query",
        json={"question": "¿cuánto crecieron los ingresos de ACME?"},
    )
    assert response.status_code == 200
    sources = response.json().get("sources", [])
    assert sources, "debe recuperarse al menos una fuente"
    # El primer resultado debe ser el documento de negocio, no el irrelevante.
    assert sources[0]["metadata"]["filename"] == "acme.txt"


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


@pytest.mark.skipif(
    VECTOR_BACKEND != "chroma",
    reason="requiere VECTOR_STORE_BACKEND=chroma y el servicio chromadb (docker compose)",
)
async def test_chroma_semantic_ingestion_and_retrieval(client) -> None:
    """End-to-end contra ChromaDB: ingesta, búsqueda semántica y metadatos.

    Solo se ejecuta cuando el vector store activo es ChromaDB (configuración de
    `docker-compose.yml`), validando así el pipeline RAG con el backend real.
    """
    files = {"file": ("chroma-resultados.txt", DOC_CONTENT.encode("utf-8"), "text/plain")}
    ingest = await client.post("/api/v1/documents/ingest", files=files)
    assert ingest.status_code == 201
    doc_id = ingest.json()["document_id"]

    query = await client.post(
        "/api/v1/query",
        json={"question": "¿qué dice el informe sobre ACME?"},
    )
    assert query.status_code == 200
    body = query.json()
    assert body["status"] == "ok"
    assert body["answer"] and "ACME" in body["answer"]
    assert body["sources"]
    assert body["sources"][0]["metadata"]["filename"] == "chroma-resultados.txt"
    assert doc_id in body["sources"][0]["id"]

