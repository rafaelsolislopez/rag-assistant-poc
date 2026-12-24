"""Tests unitarios de la capa de persistencia abstracta (`app/db/`)."""

import pytest
from pydantic import BaseModel, ConfigDict

from app.db.base_repository import DuplicateItemError, ItemNotFoundError
from app.db.memory_repository import MemoryRepository

pytestmark = pytest.mark.unit


class Item(BaseModel):
    """Modelo de ejemplo para ejercitar el repositorio en memoria."""

    model_config = ConfigDict(strict=True)

    name: str
    description: str = ""


def test_crud_full_lifecycle() -> None:
    """Ciclo de vida completo: create → read → update → list → delete."""
    repo: MemoryRepository[Item] = MemoryRepository()

    item_id = repo.create(Item(name="A", description="d"))
    assert item_id
    assert len(repo) == 1

    assert repo.read(item_id).name == "A"
    assert repo.read(item_id).description == "d"

    updated = repo.update(item_id, Item(name="A", description="d2"))
    assert updated.description == "d2"

    assert len(repo.list()) == 1

    deleted = repo.delete(item_id)
    assert deleted.name == "A"
    assert len(repo) == 0


def test_crud_error_paths() -> None:
    """Los identificadores inexistentes y duplicados deben fallar con excepciones propias."""
    repo: MemoryRepository[Item] = MemoryRepository()

    with pytest.raises(ItemNotFoundError):
        repo.read("missing")

    with pytest.raises(ItemNotFoundError):
        repo.update("missing", Item(name="x"))

    with pytest.raises(ItemNotFoundError):
        repo.delete("missing")

    repo.create(Item(name="A"), item_id="fixed-id")
    with pytest.raises(DuplicateItemError):
        repo.create(Item(name="B"), item_id="fixed-id")


def test_clear_empties_repository() -> None:
    """`clear()` debe vaciar el repositorio por completo."""
    repo: MemoryRepository[Item] = MemoryRepository()
    repo.create(Item(name="A"))
    repo.create(Item(name="B"))

    repo.clear()

    assert len(repo) == 0
    assert repo.list() == []
