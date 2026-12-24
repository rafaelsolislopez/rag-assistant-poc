"""Tests unitarios del endpoint de salud (enfoque TDD)."""

import asyncio

import httpx
import pytest

from app.main import app

# Los tests de este módulo son unitarios.
pytestmark = pytest.mark.unit


def _request(method: str, path: str) -> httpx.Response:
    """Ejecuta una petición ASGI de forma síncrona para su uso en pytest."""

    async def _make_request() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test"
        ) as client:
            return await client.request(method, path)

    return asyncio.run(_make_request())


def test_health_returns_ok() -> None:
    """GET /api/v1/health debe responder HTTP 200 con status=ok."""
    response = _request("GET", "/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"]
    assert body["environment"]


def test_health_method_not_allowed() -> None:
    """POST sobre /api/v1/health debe responder 405 (solo GET permitido)."""
    response = _request("POST", "/api/v1/health")
    assert response.status_code == 405


def test_root_returns_service_info() -> None:
    """GET / debe responder HTTP 200 con información del servicio."""
    response = _request("GET", "/")

    assert response.status_code == 200
    body = response.json()
    assert body["service"]
    assert body["health"] == "/api/v1/health"
