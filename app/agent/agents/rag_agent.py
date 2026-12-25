"""Agente especializado en búsqueda RAG y síntesis contextualizada.

Encapsula el bucle ReAct (recuperar → razonar → generar) con política de
reintentos y fallback, devolviendo la respuesta junto a sus fuentes.
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from typing import Any

from app.agent.llm import LLMProvider, get_llm_provider
from app.agent.prompts.rag_prompts import build_rag_prompt
from app.agent.token_usage import compute_usage
from app.agent.tools.retriever_tool import search_vector_store
from app.core.config import get_settings
from app.core.constants import INTENT_RAG_SEARCH

logger = logging.getLogger(__name__)


def format_source(chunk: dict) -> dict:
    """Convierte un fragmento recuperado en una fuente citable (id + score + metadatos)."""
    return {"id": chunk["id"], "score": chunk["score"], "metadata": chunk["metadata"]}


class RAGAgent:
    """Agente orientado a recuperación aumentada y síntesis."""

    def __init__(
        self,
        *,
        top_k: int | None = None,
        llm: LLMProvider | None = None,
        max_retries: int = 2,
        intent: str = INTENT_RAG_SEARCH,
    ) -> None:
        self._top_k = top_k if top_k is not None else get_settings().retriever_top_k
        self._llm = llm or get_llm_provider()
        self._max_retries = max_retries
        self._intent = intent

    async def run(self, query: str) -> dict[str, Any]:
        """Ejecuta el bucle RAG y devuelve una respuesta fundamentada con fuentes."""
        try:
            chunks = await search_vector_store(query, top_k=self._top_k)
            context = [c["text"] for c in chunks]
            prompt = build_rag_prompt(query, context)
            answer = await self._invoke_llm_with_retries(prompt, context)
            usage = compute_usage(prompt, answer)
            return {
                "status": "ok",
                "answer": answer,
                "sources": [format_source(c) for c in chunks],
                "intent": self._intent,
                "usage": usage.to_dict(),
            }
        except Exception as exc:
            logger.exception("El LLM no respondió tras %d reintentos.", self._max_retries)
            return {"status": "error", "error": "llm_unavailable", "detail": str(exc)}

    async def stream(self, query: str) -> AsyncIterator[dict]:
        """Ejecuta el agente emitiendo eventos (sources, delta, done) para SSE."""
        chunks = await search_vector_store(query, top_k=self._top_k)
        context = [c["text"] for c in chunks]
        yield {"event": "sources", "data": [format_source(c) for c in chunks]}

        prompt = build_rag_prompt(query, context)
        tokens: list[str] = []
        async for token in self._llm.stream(prompt, context):
            tokens.append(token)
            yield {"event": "delta", "data": token}
        answer = "".join(tokens)
        usage = compute_usage(prompt, answer)
        yield {"event": "usage", "data": usage.to_dict()}
        yield {"event": "done", "data": "[DONE]"}

    async def _invoke_llm_with_retries(self, prompt: str, context: list[str]) -> str:
        """Invoca al LLM aplicando la política de reintentos ante excepciones."""
        last_error: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                return await self._llm.generate(prompt, context)
            except Exception as exc:
                last_error = exc
                logger.warning("Reintento %d/%d del LLM fallido: %s", attempt, self._max_retries, exc)
        raise RuntimeError("LLM no disponible tras agotar los reintentos") from last_error
