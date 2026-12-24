"""Arnés de ejecución del agente RAG.

Controla el bucle de ejecución (ReAct), la política de reintentos y el
manejo de excepciones de las llamadas al LLM.
"""

import logging
from typing import Any

from app.agent.rails.input_rails import validate_user_input
from app.agent.rails.output_rails import validate_agent_output

logger = logging.getLogger(__name__)


class AgentHarness:
    """Orquesta la ejecución completa del agente: rails entrada → LLM → rails salida."""

    def __init__(self, *, max_retries: int = 2) -> None:
        self._max_retries = max_retries

    async def run(self, user_input: str) -> dict[str, Any]:
        """Ejecuta el agente ante una entrada del usuario.

        Flujo:
        1. Validación de entrada (guardarraíles de entrada).
        2. Invocación del LLM con política de reintentos.
        3. Validación de salida (guardarraíles de salida).
        """
        if not validate_user_input(user_input):
            logger.warning("Entrada rechazada por los guardarraíles de entrada.")
            return {"status": "rejected", "error": "input_validation_failed"}

        try:
            response = await self._invoke_llm_with_retries(user_input)
        except Exception as exc:
            logger.exception("El LLM no respondió tras %d reintentos.", self._max_retries)
            return {"status": "error", "error": "llm_unavailable", "detail": str(exc)}

        if not validate_agent_output(response):
            logger.error("La salida del LLM no superó los guardarraíles de salida.")
            return {"status": "error", "error": "output_validation_failed"}

        return response

    async def _invoke_llm_with_retries(self, user_input: str) -> dict[str, Any]:
        """Invoca al LLM aplicando la política de reintentos ante excepciones."""
        last_error: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                return await self._invoke_llm(user_input)
            except Exception as exc:  # TODO: acotar a excepciones del proveedor LLM
                last_error = exc
                logger.warning(
                    "Reintento %d/%d del LLM fallido: %s", attempt, self._max_retries, exc
                )
        raise RuntimeError("LLM no disponible tras agotar los reintentos") from last_error

    async def _invoke_llm(self, user_input: str) -> dict[str, Any]:
        """PLACEHOLDER: sustituir por la llamada real al proveedor LLM.

        La implementación final orquestará el bucle ReAct (Razonamiento →
        Acción → Observación) usando las plantillas de `app.agent.prompts`
        y las herramientas de `app.agent.tools`.
        """
        # TODO: integrar con el proveedor LLM (OpenAI, Anthropic, vLLM, ...).
        return {
            "status": "ok",
            "answer": "Respuesta placeholder del agente RAG.",
            "sources": [],
        }
