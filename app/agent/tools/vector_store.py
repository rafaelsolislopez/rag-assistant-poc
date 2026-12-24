"""Abstracción e implementaciones del almacén vectorial.

La capa agéntica depende de la interfaz `VectorStore`. Las implementaciones —
en memoria (dev/tests) y ChromaDB (producción) — son intercambiables.
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from functools import lru_cache

from app.core.config import get_settings

DEFAULT_COLLECTION = "documents"


class VectorStore(ABC):
    """Contrato del almacén vectorial."""

    @abstractmethod
    def add(
        self,
        collection: str,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        """Añade vectores con sus documentos y metadatos a una colección."""

    @abstractmethod
    def query(self, collection: str, query_embedding: list[float], top_k: int) -> list[dict]:
        """Devuelve los `top_k` documentos más similares al embedding de consulta."""

    @abstractmethod
    def count(self, collection: str) -> int:
        """Devuelve el número de vectores de una colección."""

    @abstractmethod
    def reset(self) -> None:
        """Vacía todas las colecciones."""


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Coseno de similitud entre dos vectores densos."""
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


class InMemoryVectorStore(VectorStore):
    """Almacén vectorial en memoria con búsqueda por coseno (dev/tests)."""

    def __init__(self) -> None:
        self._collections: dict[str, list[dict]] = {}

    def add(
        self,
        collection: str,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        col = self._collections.setdefault(collection, [])
        for item_id, embedding, document, metadata in zip(ids, embeddings, documents, metadatas):
            col.append(
                {"id": item_id, "embedding": embedding, "document": document, "metadata": metadata}
            )

    def query(self, collection: str, query_embedding: list[float], top_k: int) -> list[dict]:
        scored: list[dict] = []
        for item in self._collections.get(collection, []):
            score = _cosine_similarity(query_embedding, item["embedding"])
            if score > 0.0:
                scored.append(
                    {
                        "id": item["id"],
                        "text": item["document"],
                        "score": score,
                        "metadata": item["metadata"],
                    }
                )
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]

    def count(self, collection: str) -> int:
        return len(self._collections.get(collection, []))

    def reset(self) -> None:
        self._collections.clear()


class ChromaVectorStore(VectorStore):
    """Almacén vectorial sobre ChromaDB (cliente HTTP, carga perezosa)."""

    def __init__(self, host: str, port: int) -> None:
        self._host = host
        self._port = port
        self._client = None

    def _get_client(self):
        if self._client is None:
            import chromadb

            self._client = chromadb.HttpClient(host=self._host, port=self._port)
        return self._client

    def add(
        self,
        collection: str,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        col = self._get_client().get_or_create_collection(name=collection)
        col.add(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)

    def query(self, collection: str, query_embedding: list[float], top_k: int) -> list[dict]:
        col = self._get_client().get_or_create_collection(name=collection)
        result = col.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        return [
            {"id": id_, "text": doc, "score": 1.0 - dist, "metadata": meta or {}}
            for id_, doc, dist, meta in zip(
                result["ids"][0],
                result["documents"][0],
                result["distances"][0],
                result["metadatas"][0],
            )
        ]

    def count(self, collection: str) -> int:
        return self._get_client().get_or_create_collection(name=collection).count()

    def reset(self) -> None:
        client = self._get_client()
        for col in client.list_collections():
            client.delete_collection(col.name)


@lru_cache
def get_vector_store() -> VectorStore:
    """Fábrica del almacén vectorial según la configuración."""
    settings = get_settings()
    if settings.vector_store_backend == "chroma":
        return ChromaVectorStore(host=settings.chroma_host, port=settings.chroma_port)
    return InMemoryVectorStore()
