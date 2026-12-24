"""Contrato de persistencia (arquitectura limpia).

Define la interfaz estable `BaseRepository` de la que dependen el dominio y la
capa de interfaz, junto a las excepciones propias de la capa de persistencia.
Las implementaciones concretas (en memoria, SQL, NoSQL, vectorial...) se ubican
en ficheros separados y sólo deben cumplir este contrato.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from pydantic import BaseModel

ModelT = TypeVar("ModelT", bound=BaseModel)


class RepositoryError(Exception):
    """Base de todas las excepciones de la capa de persistencia."""


class DuplicateItemError(RepositoryError):
    """Se lanza al intentar crear un elemento con un identificador ya existente."""


class ItemNotFoundError(RepositoryError):
    """Se lanza al leer/actualizar/borrar un identificador inexistente."""


class BaseRepository(ABC, Generic[ModelT]):
    """Interfaz abstracta del repositorio CRUD, tipada con modelos Pydantic."""

    @abstractmethod
    def create(self, item: ModelT, *, item_id: str | None = None) -> str:
        """Crea un elemento y devuelve su identificador."""

    @abstractmethod
    def read(self, item_id: str) -> ModelT:
        """Devuelve el elemento asociado al identificador."""

    @abstractmethod
    def list(self) -> list[tuple[str, ModelT]]:
        """Devuelve todos los pares (id, elemento) almacenados."""

    @abstractmethod
    def update(self, item_id: str, item: ModelT) -> ModelT:
        """Sustituye un elemento existente y devuelve el nuevo valor."""

    @abstractmethod
    def delete(self, item_id: str) -> ModelT:
        """Elimina y devuelve el elemento asociado al identificador."""

    @abstractmethod
    def clear(self) -> None:
        """Vacía el repositorio eliminando todos los elementos."""
