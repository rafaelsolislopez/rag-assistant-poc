"""Tests de integración del endpoint de documentación técnica."""

import pytest

pytestmark = pytest.mark.integration


async def test_documentation_index(client) -> None:
    """GET /api/v1/documentation debe devolver el índice."""
    response = await client.get("/api/v1/documentation")

    assert response.status_code == 200
    body = response.json()
    assert body["kind"] == "index"
    assert "class_diagram" in body["content"]


async def test_documentation_class_diagram(client) -> None:
    """GET /api/v1/documentation/class_diagram debe devolver Mermaid."""
    response = await client.get("/api/v1/documentation/class_diagram")

    assert response.status_code == 200
    body = response.json()
    assert body["kind"] == "class_diagram"
    assert "classDiagram" in body["content"]


async def test_documentation_unknown_kind_returns_404(client) -> None:
    """Un `kind` desconocido debe devolver 404."""
    response = await client.get("/api/v1/documentation/no_existe")

    assert response.status_code == 404
