"""Tests de integración: flujo completo CRUD en memoria + capa agéntica + API.

Cubre el ciclo de vida completo del repositorio en memoria (create/read/
update/delete/errors), la llamada a la capa agéntica (`app/agent/harness.py`)
y los endpoints HTTP del servicio (incluido `/metrics`).
"""

import asyncio

import httpx
import pytest
from pydantic import BaseModel

from app.agent.harness import AgentHarness
from app.core.memory_store import (
    DuplicateItemError,
    InMemoryStore,
    ItemNotFoundError,
)
from app.main import app

# Todos los tests de este módulo son de integración.
pytestmark = pytest.mark.integration


class Document(BaseModel):
    """Modelo de ejemplo para ejercitar el repositorio en memoria."""

    title: str
    content: str


# ---------------------------------------------------------------------------
# CRUD en memoria
# ---------------------------------------------------------------------------


def test_crud_full_lifecycle() -> None:
    """Ciclo de vida completo: create → read → update → list → delete."""
    store: InMemoryStore[Document] = InMemoryStore()

    # CREATE
    doc_id = store.create(Document(title="A", content="contenido A"))
    assert doc_id
    assert len(store) == 1

    # READ
    stored = store.read(doc_id)
    assert stored.title == "A"
    assert stored.content == "contenido A"

    # UPDATE
    updated = store.update(doc_id, Document(title="A", content="contenido A v2"))
    assert updated.content == "contenido A v2"
    assert store.read(doc_id).content == "contenido A v2"

    # LIST
    items = store.list()
    assert len(items) == 1
    assert items[0][0] == doc_id
    assert items[0][1].title == "A"

    # DELETE
    deleted = store.delete(doc_id)
    assert deleted.title == "A"
    assert len(store) == 0

    # Tras borrar, la lectura debe fallar
    with pytest.raises(ItemNotFoundError):
        store.read(doc_id)


def test_crud_error_paths() -> None:
    """Los accesos a identificadores inexistentes y duplicados deben fallar."""
    store: InMemoryStore[Document] = InMemoryStore()

    with pytest.raises(ItemNotFoundError):
        store.read("missing")

    with pytest.raises(ItemNotFoundError):
        store.update("missing", Document(title="x", content="y"))

    with pytest.raises(ItemNotFoundError):
        store.delete("missing")

    # CREATE con identificador fijo y duplicado
    store.create(Document(title="A", content="c"), item_id="fixed-id")
    with pytest.raises(DuplicateItemError):
        store.create(Document(title="B", content="c"), item_id="fixed-id")


# ---------------------------------------------------------------------------
# Capa agéntica
# ---------------------------------------------------------------------------


def test_agent_full_flow() -> None:
    """La capa agéntica debe devolver una respuesta válida ante una entrada correcta."""
    harness = AgentHarness()
    response = asyncio.run(harness.run("¿Qué dice el informe?"))

    assert response["status"] == "ok"
    assert response["answer"]


def test_agent_rejects_invalid_input() -> None:
    """Las entradas en blanco son rechazadas por los guardarraíles de entrada."""
    harness = AgentHarness()
    response = asyncio.run(harness.run("   "))

    assert response["status"] == "rejected"


# ---------------------------------------------------------------------------
# API de FastAPI (capa de interfaz)
# ---------------------------------------------------------------------------


def _request(method: str, path: str) -> httpx.Response:
    """Ejecuta una petición ASGI de forma síncrona para su uso en pytest."""

    async def _make_request() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test"
        ) as client:
            return await client.request(method, path)

    return asyncio.run(_make_request())


def test_api_root_and_health() -> None:
    """GET / y GET /api/v1/health deben responder HTTP 200."""
    root = _request("GET", "/")
    assert root.status_code == 200

    health = _request("GET", "/api/v1/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"


def test_api_metrics_endpoint() -> None:
    """GET /metrics debe exponer las métricas Prometheus en texto plano."""
    response = _request("GET", "/metrics")

    assert response.status_code == 200
    body = response.text
    assert "http_requests_total" in body
