"""Clasificador de intención del usuario (Router).

Determina, mediante heurística determinista, a qué agente especializado debe
enrutarse cada consulta: `RAG_SEARCH`, `DOCUMENTATION`, `DATA_ANALYSIS` o
`GENERAL_CHAT`. Mantenerlo sin LLM permite pruebas reproducibles y un fallback
rápido.
"""

from __future__ import annotations

from enum import Enum

from app.core.constants import (
    INTENT_DATA_ANALYSIS,
    INTENT_DOCUMENTATION,
    INTENT_GENERAL_CHAT,
    INTENT_RAG_SEARCH,
    INTENT_SECURITY,
)


class Intent(str, Enum):
    """Intenciones soportadas por el router.

    `SECURITY_CHECK` se mantiene como alias retrocompatible de `SECURITY`.
    """

    RAG_SEARCH = INTENT_RAG_SEARCH
    DOCUMENTATION = INTENT_DOCUMENTATION
    DATA_ANALYSIS = INTENT_DATA_ANALYSIS
    SECURITY = INTENT_SECURITY
    SECURITY_CHECK = INTENT_SECURITY
    GENERAL_CHAT = INTENT_GENERAL_CHAT


_DOCUMENTATION_KEYWORDS = (
    "documentación",
    "documentacion",
    "manual",
    "diagram",
    "mermaid",
    "uml",
    "arquitectura",
    "testing",
    "seguridad",
    "gobernanza",
)
_DATA_KEYWORDS = (
    "data",
    "dato",
    "datos",
    "análisis",
    "analisis",
    "estadística",
    "estadistica",
    "grafico",
    "gráfico",
    "tendencia",
)
_SECURITY_KEYWORDS = (
    "prompt injection",
    "injection",
    "inyección",
    "inyeccion",
    "security check",
    "ataque de inyección",
    "ataque de inyeccion",
)
_QUESTION_MARKERS = ("¿", "?", "cómo", "como", "qué", "que ", "cuál", "cuanto", "cuánto", "cuáles")


class RouterAgent:
    """Clasifica la intención de una consulta de usuario."""

    def classify(self, user_input: str) -> Intent:
        """Devuelve la intención más probable para la entrada dada."""
        text = user_input.lower()

        if any(keyword in text for keyword in _DOCUMENTATION_KEYWORDS):
            return Intent.DOCUMENTATION
        if any(keyword in text for keyword in _DATA_KEYWORDS):
            return Intent.DATA_ANALYSIS
        if any(keyword in text for keyword in _SECURITY_KEYWORDS):
            return Intent.SECURITY
        if any(marker in text for marker in _QUESTION_MARKERS):
            return Intent.RAG_SEARCH
        return Intent.GENERAL_CHAT
