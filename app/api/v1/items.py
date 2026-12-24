"""Endpoints REST CRUD para la entidad `Item`.

Implementa el CRUD completo sobre la capa de persistencia abstracta
(`app/db/base_repository.py`) inyectada por dependencia, de modo que la
implementación en memoria pueda sustituirse por una base de datos real sin
modificar esta interfaz HTTP.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict

from app.api.v1.schemas import ItemCreate, ItemResponse, ItemUpdate
from app.db.base_repository import (
    BaseRepository,
    DuplicateItemError,
    ItemNotFoundError,
)
from app.db.memory_repository import MemoryRepository

router = APIRouter(tags=["items"])


class Item(BaseModel):
    """Modelo de dominio del elemento persistido (el `id` es la clave del repo)."""

    model_config = ConfigDict(strict=True)

    name: str
    description: str = ""


# Almacén por defecto (singleton). En producción se sustituye vía inyección.
_repository: MemoryRepository[Item] = MemoryRepository()


def get_repository() -> BaseRepository[Item]:
    """Fábrica de dependencia que expone el repositorio a los endpoints."""
    return _repository


Repository = Annotated[BaseRepository[Item], Depends(get_repository)]


@router.post("/items", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(payload: ItemCreate, repo: Repository) -> ItemResponse:
    """Crea un nuevo elemento y devuelve su representación."""
    item = Item(name=payload.name, description=payload.description)
    try:
        item_id = repo.create(item)
    except DuplicateItemError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return ItemResponse(id=item_id, name=item.name, description=item.description)


@router.get("/items", response_model=list[ItemResponse])
async def list_items(repo: Repository) -> list[ItemResponse]:
    """Lista todos los elementos almacenados."""
    return [
        ItemResponse(id=item_id, name=item.name, description=item.description)
        for item_id, item in repo.list()
    ]


@router.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: str, repo: Repository) -> ItemResponse:
    """Devuelve un elemento por su identificador."""
    try:
        item = repo.read(item_id)
    except ItemNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return ItemResponse(id=item_id, name=item.name, description=item.description)


@router.put("/items/{item_id}", response_model=ItemResponse)
async def update_item(item_id: str, payload: ItemUpdate, repo: Repository) -> ItemResponse:
    """Actualiza (parcialmente) un elemento existente."""
    try:
        current = repo.read(item_id)
    except ItemNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    name = payload.name if payload.name is not None else current.name
    description = payload.description if payload.description is not None else current.description
    updated = repo.update(item_id, Item(name=name, description=description))
    return ItemResponse(id=item_id, name=updated.name, description=updated.description)


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: str, repo: Repository) -> None:
    """Elimina un elemento por su identificador."""
    try:
        repo.delete(item_id)
    except ItemNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
