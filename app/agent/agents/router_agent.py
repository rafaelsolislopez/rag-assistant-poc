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

    Aliases normativos v1.0: `SECURITY_AUDIT` y `DATA_QUERY` se enrutan a las
    mismas rutas canónicas que `SECURITY` y `DATA_ANALYSIS`, respectivamente
    (`SECURITY_CHECK` se mantiene como alias retrocompatible de `SECURITY`).
    """

    RAG_SEARCH = INTENT_RAG_SEARCH
    DOCUMENTATION = INTENT_DOCUMENTATION
    DATA_ANALYSIS = INTENT_DATA_ANALYSIS
    # Alias normativo v1.0 (consulta de datos → ruta de análisis).
    DATA_QUERY = INTENT_DATA_ANALYSIS
    SECURITY = INTENT_SECURITY
    SECURITY_CHECK = INTENT_SECURITY
    # Alias normativo v1.0 (auditoría de seguridad → ruta de seguridad).
    SECURITY_AUDIT = INTENT_SECURITY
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
    "data query",
    "query de datos",
    "consulta de datos",
    "consulta los datos",
)
_SECURITY_KEYWORDS = (
    "prompt injection",
    "injection",
    "inyección",
    "inyeccion",
    "security check",
    "security audit",
    "auditoría de seguridad",
    "auditoria de seguridad",
    "audit",
    "auditar",
    "ataque de inyección",
    "ataque de inyeccion",
)
_QUESTION_MARKERS = ("¿", "?", "cómo", "como", "qué", "que ", "cuál", "cuanto", "cuánto", "cuáles")


class RouterAgent:
    """Clasifica la intención de una consulta de usuario."""

    def classify(self, user_input: str) -> Intent:
        """Devuelve la intención más probable para la entrada dada.

        Las comprobaciones de seguridad se evalúan primero (prioridad
        fail-closed): cualquier consulta con patrones de inyección o auditoría
        de guardarraíles se enruta a la ruta `SECURITY` antes que la
        documentación u otros agentes.
        """
        text = user_input.lower()

        if any(keyword in text for keyword in _SECURITY_KEYWORDS):
            return Intent.SECURITY
        if any(keyword in text for keyword in _DOCUMENTATION_KEYWORDS):
            return Intent.DOCUMENTATION
        if any(keyword in text for keyword in _DATA_KEYWORDS):
            return Intent.DATA_ANALYSIS
        if any(marker in text for marker in _QUESTION_MARKERS):
            return Intent.RAG_SEARCH
        return Intent.GENERAL_CHAT
