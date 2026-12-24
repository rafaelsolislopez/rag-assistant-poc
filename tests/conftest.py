"""Fixtures compartidas para toda la suite de tests."""

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.agent.tools.vector_store import get_vector_store
from app.api.v1.items import get_repository
from app.main import app


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    """Cliente HTTP asíncrono (`httpx.AsyncClient`) contra la app ASGI."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture(autouse=True)
def _reset_items_repository() -> None:
    """Garantiza un almacén de `items` limpio antes de cada test."""
    get_repository().clear()
    yield
    get_repository().clear()


@pytest.fixture(autouse=True)
def _reset_vector_store() -> None:
    """Garantiza un vector store limpio antes de cada test."""
    get_vector_store().reset()
    yield
    get_vector_store().reset()
