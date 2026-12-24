"""Endpoint de saludo personalizado de la API v1."""

from fastapi import APIRouter

router = APIRouter(tags=["greet"])


@router.get("/greet/{name}")
async def greet(name: str) -> dict[str, str]:
    """Devuelve un saludo personalizado para el nombre indicado."""
    return {"message": f"Hola, {name}!"}
