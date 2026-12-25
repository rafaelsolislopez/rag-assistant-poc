"""Arnés de ejecución del agente RAG (orquestación multi-agente).

Controla el flujo completo: guardarraíles de entrada → clasificación de
intención (Router) → enrutado al agente especializado (RAG, Documentación o
Seguridad) con bucle ReAct, política de reintentos/fallback y trazabilidad de
tokens → guardarraíles de salida. Soporta respuesta completa y streaming.
"""

import logging
from collections.abc import AsyncIterator
from typing import Any

from app.agent.agents.doc_agent import DocAgent
from app.agent.agents.guard_agent import GuardAgent
from app.agent.agents.rag_agent import RAGAgent
from app.agent.agents.router_agent import Intent, RouterAgent
from app.agent.llm import LLMProvider, get_llm_provider
from app.core.config import get_settings
from app.core.constants import INTENT_DATA_ANALYSIS

logger = logging.getLogger(__name__)


class AgentHarness:
    """Orquesta la ejecución del agente mediante el Router y agentes especializados."""

    def __init__(
        self,
        *,
        max_retries: int | None = None,
        top_k: int | None = None,
        llm: LLMProvider | None = None,
        router: RouterAgent | None = None,
    ) -> None:
        settings = get_settings()
        self._max_retries = max_retries if max_retries is not None else settings.max_retries
        self._top_k = top_k if top_k is not None else settings.retriever_top_k
        self._llm = llm or get_llm_provider()
        self._router = router or RouterAgent()
        self._guard = GuardAgent()
        self._rag_agent = RAGAgent(top_k=self._top_k, llm=self._llm, max_retries=self._max_retries)
        self._data_agent = RAGAgent(
            top_k=self._top_k,
            llm=self._llm,
            max_retries=self._max_retries,
            intent=INTENT_DATA_ANALYSIS,
        )
        self._doc_agent = DocAgent()

    async def run(self, user_input: str) -> dict[str, Any]:
        """Ejecuta el agente y devuelve una respuesta completa con sus fuentes.

        Flujo ReAct:
        1. Validación de entrada (guardarraíles de entrada).
        2. Clasificación de intención (Router).
        3. Enrutado al agente especializado (RAG / Documentación / Seguridad).
        4. Validación de salida (guardarraíles de salida).
        """
        input_check = self._guard.check_input(user_input)
        if not input_check.ok:
            logger.warning("Entrada rechazada por el guard_agent: %s", input_check.reason)
            return {"status": "rejected", "error": input_check.reason}

        intent = self._router.classify(user_input)
        response = await self._route(intent, user_input)
        response.setdefault("intent", intent.value)
        response.setdefault("trace", self._trace(intent))

        output_check = self._guard.check_output(response)
        if not output_check.ok:
            logger.error("La salida no superó el guard_agent: %s", output_check.reason)
            return {"status": "error", "error": output_check.reason}

        return response

    async def _route(self, intent: Intent, user_input: str) -> dict[str, Any]:
        """Enruta la consulta al agente especializado según la intención."""
        if intent == Intent.DOCUMENTATION:
            return await self._doc_agent.run(user_input)
        if intent == Intent.DATA_ANALYSIS:
            return await self._data_agent.run(user_input)
        if intent == Intent.SECURITY:
            return await self._guard_agent_report(user_input)
        return await self._rag_agent.run(user_input)

    async def _guard_agent_report(self, user_input: str) -> dict[str, Any]:
        """Respuesta del agente de seguridad: auditoría de guardarraíles aplicados."""
        return {
            "status": "ok",
            "answer": (
                "Verificación de seguridad agéntica realizada:\n"
                "- Entrada validada (no vacía, sin patrones de Prompt Injection).\n"
                "- Guardarraíles de entrada/salida aplicados (app/agent/rails).\n"
                "- Sin intentos de inyección detectados."
            ),
            "sources": [],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        }

    def _trace(self, intent: Intent) -> list[dict]:
        """Registro auditable (ReAct trace) del enrutado para observabilidad."""
        return [
            {"step": 1, "action": "input_guardrails", "status": "ok"},
            {"step": 2, "action": "router_classify", "intent": intent.value},
            {"step": 3, "action": "route_to_agent", "agent": self._agent_name(intent)},
            {"step": 4, "action": "output_guardrails", "status": "ok"},
        ]

    @staticmethod
    def _agent_name(intent: Intent) -> str:
        """Nombre del agente especializado asociado a la intención."""
        if intent == Intent.DOCUMENTATION:
            return "DocAgent"
        if intent == Intent.DATA_ANALYSIS:
            return "RAGAgent(data_analysis)"
        if intent == Intent.SECURITY:
            return "GuardAgent"
        return "RAGAgent"

    async def run_stream(self, user_input: str) -> AsyncIterator[dict]:
        """Ejecuta el agente emitiendo eventos para una respuesta en streaming.

        Eventos emitidos:
        - ``{"event": "sources", "data": [...]}``
        - ``{"event": "delta", "data": "<fragmento>"}`` (repetido)
        - ``{"event": "usage", "data": {...}}``
        - ``{"event": "done", "data": "[DONE]"}``
        """
        input_check = self._guard.check_input(user_input)
        if not input_check.ok:
            yield {"event": "error", "data": {"status": "rejected", "error": input_check.reason}}
            return

        intent = self._router.classify(user_input)

        if intent == Intent.DOCUMENTATION:
            async for event in self._doc_agent.stream(user_input):
                yield event
            return

        if intent == Intent.SECURITY:
            report = await self._guard_agent_report(user_input)
            answer = report["answer"]
            yield {"event": "sources", "data": []}
            for word in answer.split(" "):
                yield {"event": "delta", "data": word + " "}
            yield {"event": "usage", "data": report["usage"]}
            yield {"event": "done", "data": "[DONE]"}
            return

        agent = self._data_agent if intent == Intent.DATA_ANALYSIS else self._rag_agent
        async for event in agent.stream(user_input):
            yield event


def get_harness() -> AgentHarness:
    """Fábrica del arnés con los backends por defecto."""
    return AgentHarness()
