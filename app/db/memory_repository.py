"""Implementación en memoria del contrato de persistencia (`BaseRepository`).

Almacén CRUD transitorio usado durante el PoC. Cumple la interfaz estable
definida en `app/db/base_repository.py`, por lo que puede sustituirse por un
respaldo real (SQL, NoSQL, almacén vectorial...) sin tocar la capa de interfaz.
"""

from __future__ import annotations

import uuid
from collections.abc import Iterator

from app.db.base_repository import (
    BaseRepository,
    DuplicateItemError,
    ItemNotFoundError,
    ModelT,
)


class MemoryRepository(BaseRepository[ModelT]):
    """Repositorio CRUD genérico en memoria, tipado con modelos Pydantic."""

    def __init__(self) -> None:
        self._items: dict[str, ModelT] = {}

    def create(self, item: ModelT, *, item_id: str | None = None) -> str:
        """Crea un nuevo elemento y devuelve su identificador.

        Si `item_id` no se proporciona, se genera un UUID v4.
        """
        item_id = item_id or str(uuid.uuid4())
        if item_id in self._items:
            raise DuplicateItemError(f"item '{item_id}' already exists")
        self._items[item_id] = item
        return item_id

    def read(self, item_id: str) -> ModelT:
        """Devuelve el elemento asociado al identificador."""
        if item_id not in self._items:
            raise ItemNotFoundError(item_id)
        return self._items[item_id]

    def list(self) -> list[tuple[str, ModelT]]:
        """Devuelve todos los pares (id, elemento) almacenados."""
        return list(self._items.items())

    def update(self, item_id: str, item: ModelT) -> ModelT:
        """Sustituye un elemento existente y devuelve el nuevo valor."""
        if item_id not in self._items:
            raise ItemNotFoundError(item_id)
        self._items[item_id] = item
        return item

    def delete(self, item_id: str) -> ModelT:
        """Elimina y devuelve el elemento asociado al identificador."""
        if item_id not in self._items:
            raise ItemNotFoundError(item_id)
        return self._items.pop(item_id)

    def clear(self) -> None:
        """Vacía el repositorio eliminando todos los elementos."""
        self._items.clear()

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items

    def __iter__(self) -> Iterator[str]:
        return iter(self._items)
