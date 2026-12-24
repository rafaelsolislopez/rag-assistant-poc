"""Proveedores de embeddings para la búsqueda vectorial.

Arquitectura limpia: la capa agéntica depende de la interfaz `EmbeddingProvider`.
Las implementaciones concretas — un embedder determinista en memoria para
desarrollo/tests y `sentence-transformers` para producción — son
intercambiables sin tocar el resto del código.
"""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from functools import lru_cache

from app.core.config import get_settings


class EmbeddingProvider(ABC):
    """Contrato para la generación de embeddings de texto."""

    @abstractmethod
    def embed(self, text: str) -> list[float]:
        """Genera el vector de embedding de un texto."""


class HashEmbedder(EmbeddingProvider):
    """Embedder determinista basado en hashing de tokens (sin dependencias).

    Textos con términos compartidos producen vectores con solape, lo que
    permite ejercitar la búsqueda vectorial (coseno) de forma reproducible.
    """

    def __init__(self, dim: int = 256) -> None:
        self.dim = dim

    def embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for token in self._tokenize(text):
            digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
            idx = int(digest, 16) % self.dim
            vec[idx] += 1.0
        return vec

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return [t for t in text.lower().split() if t]


class SentenceTransformerEmbedder(EmbeddingProvider):
    """Embedder basado en `sentence-transformers` (carga perezosa del modelo)."""

    def __init__(self, model_name: str) -> None:
        self._model_name = model_name
        self._model = None

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self._model_name)
        return self._model

    def embed(self, text: str) -> list[float]:
        model = self._get_model()
        vector = model.encode([text], convert_to_numpy=True)[0]
        return [float(x) for x in vector]


@lru_cache
def get_embedding_provider() -> EmbeddingProvider:
    """Fábrica del proveedor de embeddings según la configuración."""
    settings = get_settings()
    if settings.embedding_backend == "sentence_transformer":
        return SentenceTransformerEmbedder(settings.embedding_model)
    return HashEmbedder(dim=settings.embedding_dim)
