"""Tests de integración de los endpoints REST (greet, items CRUD, query)."""

import pytest

pytestmark = pytest.mark.integration


async def test_greet_endpoint(client) -> None:
    """GET /api/v1/greet/{name} debe devolver un saludo personalizado."""
    response = await client.get("/api/v1/greet/Mundo")

    assert response.status_code == 200
    assert response.json()["message"] == "Hola, Mundo!"


async def test_items_crud_via_api(client) -> None:
    """Ciclo CRUD completo de `/items` a través de la API HTTP."""
    # CREATE
    create = await client.post(
        "/api/v1/items", json={"name": "item-1", "description": "desc"}
    )
    assert create.status_code == 201
    body = create.json()
    assert body["name"] == "item-1"
    assert body["description"] == "desc"
    item_id = body["id"]

    # READ
    read = await client.get(f"/api/v1/items/{item_id}")
    assert read.status_code == 200
    assert read.json()["name"] == "item-1"

    # LIST
    listing = await client.get("/api/v1/items")
    assert listing.status_code == 200
    assert len(listing.json()) == 1

    # UPDATE (parcial)
    update = await client.put(f"/api/v1/items/{item_id}", json={"description": "nueva"})
    assert update.status_code == 200
    assert update.json()["description"] == "nueva"
    assert update.json()["name"] == "item-1"

    # DELETE
    delete = await client.delete(f"/api/v1/items/{item_id}")
    assert delete.status_code == 204

    # READ tras borrado -> 404
    missing = await client.get(f"/api/v1/items/{item_id}")
    assert missing.status_code == 404


async def test_items_not_found(client) -> None:
    """Leer un identificador inexistente debe devolver 404."""
    response = await client.get("/api/v1/items/does-not-exist")
    assert response.status_code == 404


async def test_query_endpoint(client) -> None:
    """POST /api/v1/query debe enrutar al agente y devolver una respuesta válida."""
    response = await client.post("/api/v1/query", json={"question": "¿Qué dice el informe?"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["answer"]


async def test_query_rejects_blank_question(client) -> None:
    """Una pregunta en blanco debe ser rechazada (HTTP 400)."""
    response = await client.post("/api/v1/query", json={"question": "   "})
    assert response.status_code == 400
