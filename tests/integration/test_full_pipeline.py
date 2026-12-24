"""Tests de integración del pipeline completo (Fase 7).

Cubre el flujo end-to-end: ingesta de documento → consulta RAG fundamentada →
streaming SSE → documentación técnica generada.
"""

import pytest

pytestmark = pytest.mark.integration

DOC_CONTENT = (
    "El informe anual de la empresa ACME indica que los ingresos totales "
    "crecieron un 42 por ciento durante el último trimestre, impulsados por "
    "el lanzamiento del nuevo producto estrella."
)


async def test_full_pipeline_ingest_query_streaming_documentation(client) -> None:
    """Flujo completo: ingesta, consulta fundamentada, streaming y documentación."""
    # 1) Ingesta del documento de prueba.
    files = {"file": ("informe.txt", DOC_CONTENT.encode("utf-8"), "text/plain")}
    ingest = await client.post("/api/v1/documents/ingest", files=files)
    assert ingest.status_code == 201
    ingest_body = ingest.json()
    assert ingest_body["status"] == "ok"
    assert ingest_body["chunks"] >= 1

    # 2) Consulta RAG fundamentada en el documento inyectado.
    query = await client.post(
        "/api/v1/query",
        json={"question": "¿Cuánto crecieron los ingresos de ACME según el informe?"},
    )
    assert query.status_code == 200
    body = query.json()
    assert body["status"] == "ok"
    assert "ACME" in body["answer"], "la respuesta no está fundamentada en el documento"
    assert body["sources"]
    source_filenames = {s["metadata"]["filename"] for s in body["sources"]}
    assert "informe.txt" in source_filenames

    # 3) Streaming SSE.
    stream = await client.post(
        "/api/v1/query",
        json={"question": "¿qué dice el informe?", "stream": True},
    )
    assert stream.status_code == 200
    assert stream.headers["content-type"].startswith("text/event-stream")
    assert "data:" in stream.text

    # 4) Documentación técnica generada por el DocumentationSkill.
    doc = await client.get("/api/v1/documentation/class_diagram")
    assert doc.status_code == 200
    assert "classDiagram" in doc.json()["content"]
