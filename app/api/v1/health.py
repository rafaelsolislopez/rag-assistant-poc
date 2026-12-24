"""Endpoint de salud de la API v1."""

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict:
    """Devuelve el estado del servicio junto a su nombre y entorno."""
    settings = get_settings()
    return {
        "status": "ok",
        "service": settings.project_name,
        "environment": settings.environment,
    }
