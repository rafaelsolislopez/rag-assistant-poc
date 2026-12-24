"""Punto de entrada de la aplicación FastAPI."""

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.v1.health import router as health_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.project_name,
    version="0.1.0",
)

# Registro de routers de la API v1 bajo el prefijo /api/v1
app.include_router(health_router, prefix="/api/v1")

# Instrumentación de métricas Prometheus, expuestas en el endpoint /metrics
instrumentator = Instrumentator().instrument(app)
instrumentator.expose(app, endpoint="/metrics", include_in_schema=False)


@app.get("/")
async def root() -> dict:
    """Ruta raíz con información básica del servicio."""
    return {
        "service": settings.project_name,
        "status": "ok",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
