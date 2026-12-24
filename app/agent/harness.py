"""Arnés de ejecución del agente RAG.

Controla el flujo completo: guardarraíles de entrada → recuperación de
fragmentos (retriever) → inyección en el prompt → LLM (con política de
reintentos) → guardarraíles de salida. Soporta respuesta completa y streaming.
"""

import logging
from collections.abc import AsyncIterator
from typing import Any

from app.agent.llm import LLMProvider, get_llm_provider
from app.agent.prompts.rag_prompts import build_rag_prompt
from app.agent.rails.input_rails import validate_user_input
from app.agent.rails.output_rails import validate_agent_output
from app.agent.tools.retriever_tool import search_vector_store
from app.core.config import get_settings

logger = logging.getLogger(__name__)


def _format_source(chunk: dict) -> dict:
    """Convierte un fragmento recuperado en una fuente citable (id + score + metadatos)."""
    return {"id": chunk["id"], "score": chunk["score"], "metadata": chunk["metadata"]}


class AgentHarness:
    """Orquesta la ejecución completa del agente RAG."""

    def __init__(
        self,
        *,
        max_retries: int = 2,
        top_k: int | None = None,
        llm: LLMProvider | None = None,
    ) -> None:
        self._max_retries = max_retries
        self._top_k = top_k if top_k is not None else get_settings().retriever_top_k
        self._llm = llm or get_llm_provider()

    async def run(self, user_input: str) -> dict[str, Any]:
        """Ejecuta el agente y devuelve una respuesta completa con sus fuentes.

        Flujo:
        1. Validación de entrada (guardarraíles de entrada).
        2. Recuperación de fragmentos relevantes (retriever).
        3. Inyección del contexto en el prompt y llamada al LLM (con reintentos).
        4. Validación de salida (guardarraíles de salida).
        """
        if not validate_user_input(user_input):
            logger.warning("Entrada rechazada por los guardarraíles de entrada.")
            return {"status": "rejected", "error": "input_validation_failed"}

        try:
            chunks = await search_vector_store(user_input, top_k=self._top_k)
            context = [c["text"] for c in chunks]
            prompt = build_rag_prompt(user_input, context)
            answer = await self._invoke_llm_with_retries(prompt, context)
            response = {
                "status": "ok",
                "answer": answer,
                "sources": [_format_source(c) for c in chunks],
            }
        except Exception as exc:
            logger.exception("El LLM no respondió tras %d reintentos.", self._max_retries)
            return {"status": "error", "error": "llm_unavailable", "detail": str(exc)}

        if not validate_agent_output(response):
            logger.error("La salida del LLM no superó los guardarraíles de salida.")
            return {"status": "error", "error": "output_validation_failed"}

        return response

    async def run_stream(self, user_input: str) -> AsyncIterator[dict]:
        """Ejecuta el agente emitiendo eventos para una respuesta en streaming.

        Eventos emitidos:
        - ``{"event": "sources", "data": [...]}``
        - ``{"event": "delta", "data": "<fragmento>"}`` (repetido)
        - ``{"event": "done", "data": "[DONE]"}``
        """
        if not validate_user_input(user_input):
            yield {"event": "error", "data": {"status": "rejected", "error": "input_validation_failed"}}
            return

        chunks = await search_vector_store(user_input, top_k=self._top_k)
        context = [c["text"] for c in chunks]
        yield {"event": "sources", "data": [_format_source(c) for c in chunks]}

        prompt = build_rag_prompt(user_input, context)
        async for token in self._llm.stream(prompt, context):
            yield {"event": "delta", "data": token}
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


def get_harness() -> AgentHarness:
    """Fábrica del arnés con los backends por defecto."""
    return AgentHarness()
