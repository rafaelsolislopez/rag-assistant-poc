"""Capa de persistencia: abstracción (`BaseRepository`) e implementaciones.

Sigue los principios de arquitectura limpia: el dominio y la interfaz HTTP
dependen del contrato estable definido en `base_repository.py`, de modo que
sustituir el almacén en memoria por una base de datos real no requiere tocar
la lógica de negocio ni los endpoints.
"""

from app.db.base_repository import (
    BaseRepository,
    DuplicateItemError,
    ItemNotFoundError,
    RepositoryError,
)
from app.db.memory_repository import MemoryRepository

__all__ = [
    "BaseRepository",
    "MemoryRepository",
    "RepositoryError",
    "DuplicateItemError",
    "ItemNotFoundError",
]
