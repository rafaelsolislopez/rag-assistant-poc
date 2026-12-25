"""Punto de entrada de la aplicación FastAPI."""

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.v1.greet import router as greet_router
from app.api.v1.documents import router as documents_router
from app.api.v1.documentation import router as documentation_router
from app.api.v1.health import router as health_router
from app.api.v1.items import router as items_router
from app.api.v1.query import router as query_router
from app.core.config import get_settings
from app.core.logging import configure_logging

settings = get_settings()

# Configuración de logging estructurado (structlog → JSON).
configure_logging()

app = FastAPI(
    title=settings.project_name,
    version=settings.app_version,
)

# Registro de routers de la API v1 bajo el prefijo /api/v1
app.include_router(health_router, prefix="/api/v1")
app.include_router(greet_router, prefix="/api/v1")
app.include_router(items_router, prefix="/api/v1")
app.include_router(query_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(documentation_router, prefix="/api/v1")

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
