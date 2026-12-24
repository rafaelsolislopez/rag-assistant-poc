"""Herramientas ejecutables del agente (búsqueda vectorial, metadatos PDF...)."""

from collections.abc import Callable
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

# Registro (provisional) de herramientas descubribles por el agente.
TOOL_REGISTRY: list[str] = []


def tool(func: F) -> F:
    """Decorador que marca y registra una función como herramienta del agente."""
    if func.__name__ not in TOOL_REGISTRY:
        TOOL_REGISTRY.append(func.__name__)
    return func


@tool
async def search_vector_store(query: str) -> list[dict]:
    """Plantilla: búsqueda semántica de documentos en el almacén vectorial.

    Pendiente de implementar: conexión real con el índice vectorial.
    Formato esperado de cada resultado:
        {"id": str, "text": str, "score": float, "metadata": dict}
    """
    # TODO: conectar con el almacén vectorial real.
    return []
