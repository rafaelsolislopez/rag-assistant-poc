"""Habilidad de ingesta: carga → fragmenta → embebe → indexa.

Encapsula el flujo completo de ingesta de un documento en el vector store,
componiendo las herramientas atómicas de carga/fragmentación y los proveedores
de embeddings y almacén vectorial.
"""

from __future__ import annotations

import uuid
from functools import lru_cache

from app.agent.skills.base_skill import BaseSkill
from app.agent.tools.document_loader import chunk_text, load_document
from app.agent.tools.embeddings import EmbeddingProvider, get_embedding_provider
from app.agent.tools.vector_store import DEFAULT_COLLECTION, VectorStore, get_vector_store


class IngestionSkill(BaseSkill):
    """Orquesta el flujo de ingesta de documentos en el vector store."""

    name = "ingestion"
    description = "Carga, fragmenta, embebe e indexa documentos en el vector store."

    def __init__(
        self,
        vector_store: VectorStore | None = None,
        embedding_provider: EmbeddingProvider | None = None,
        collection: str = DEFAULT_COLLECTION,
    ) -> None:
        self._vector_store = vector_store or get_vector_store()
        self._embedding_provider = embedding_provider or get_embedding_provider()
        self._collection = collection

    async def execute(
        self,
        content: str | bytes,
        filename: str,
        metadata: dict | None = None,
    ) -> dict:
        """Carga, fragmenta, embebe e indexa un documento; devuelve su resumen."""
        text = load_document(content, filename)
        chunks = chunk_text(text)

        document_id = str(uuid.uuid4())
        base_metadata: dict = {"filename": filename, "document_id": document_id}
        if metadata:
            base_metadata.update(metadata)

        ids: list[str] = []
        embeddings: list[list[float]] = []
        documents: list[str] = []
        metadatas: list[dict] = []
        for i, chunk in enumerate(chunks):
            ids.append(f"{document_id}:{i}")
            embeddings.append(self._embedding_provider.embed(chunk))
            documents.append(chunk)
            metadatas.append({**base_metadata, "chunk_index": i})

        self._vector_store.add(self._collection, ids, embeddings, documents, metadatas)

        return {
            "document_id": document_id,
            "filename": filename,
            "chunks": len(chunks),
            "ids": ids,
        }


@lru_cache
def get_ingestion_skill() -> IngestionSkill:
    """Fábrica de la habilidad de ingesta con los backends por defecto."""
    return IngestionSkill()
