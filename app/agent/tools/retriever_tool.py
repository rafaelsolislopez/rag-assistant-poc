"""Herramientas ejecutables del agente (búsqueda vectorial sobre ChromaDB)."""

from collections.abc import Callable
from typing import Any, TypeVar

from app.agent.tools.embeddings import get_embedding_provider
from app.agent.tools.vector_store import DEFAULT_COLLECTION, get_vector_store

F = TypeVar("F", bound=Callable[..., Any])

# Registro (provisional) de herramientas descubibles por el agente.
TOOL_REGISTRY: list[str] = []


def tool(func: F) -> F:
    """Decorador que marca y registra una función como herramienta del agente."""
    if func.__name__ not in TOOL_REGISTRY:
        TOOL_REGISTRY.append(func.__name__)
    return func


@tool
async def search_vector_store(
    query: str,
    top_k: int = 4,
    collection: str = DEFAULT_COLLECTION,
) -> list[dict]:
    """Búsqueda semántica de documentos en el almacén vectorial.

    Genera el embedding de la consulta, interroga al vector store y devuelve
    los `top_k` fragmentos más relevantes con su texto y metadatos.

    Formato de cada resultado:
        {"id": str, "text": str, "score": float, "metadata": dict}
    """
    embedding_provider = get_embedding_provider()
    vector_store = get_vector_store()
    query_embedding = embedding_provider.embed(query)
    return vector_store.query(collection, query_embedding, top_k)
