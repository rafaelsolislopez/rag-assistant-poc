"""Agente especializado en documentación técnica y diagramas.

Delega en el `DocumentationSkill` para generar manuales y diagramas Mermaid.
Detecta el tipo de documento solicitado (manual de usuario, arquitectura,
gobernanza, diagramas...) a partir de palabras clave de la consulta.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

from app.agent.skills.documentation_skill import get_documentation_skill
from app.core.constants import INTENT_DOCUMENTATION

_KIND_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("class_diagram", ("diagrama de clases", "diagrama de clases", "class diagram", "uml", "clases")),
    ("sequence_diagram", ("diagrama de secuencia", "sequence diagram", "secuencia")),
    ("user_manual", ("manual de usuario", "como se usa", "cómo se usa", "guía de usuario")),
    ("architecture_manual", ("arquitectura", "técnico", "manual técnico", "clean architecture", "manual de arquitectura")),
    ("testing_manual", ("testing", "pruebas", "tests")),
    ("governance_manual", ("gobernanza", "governance", "matriz", "matriz anti", "injection", "seguridad", "tokens", "coste")),
)


class DocAgent:
    """Agente que responde con documentación técnica generada."""

    def __init__(self) -> None:
        self._skill = get_documentation_skill()

    def _detect_kind(self, user_input: str) -> str:
        """Devuelve el `kind` de documentación más probable según la consulta."""
        text = user_input.lower()
        for kind, keywords in _KIND_KEYWORDS:
            if any(keyword in text for keyword in keywords):
                return kind
        return "index"

    async def run(self, user_input: str) -> dict[str, Any]:
        """Genera la documentación solicitada según la consulta del usuario."""
        kind = self._detect_kind(user_input)
        result = await self._skill.execute(kind=kind)
        return {
            "status": "ok",
            "answer": result["content"],
            "sources": [],
            "intent": INTENT_DOCUMENTATION,
            "kind": kind,
        }

    async def stream(self, user_input: str) -> AsyncIterator[dict]:
        """Emite la documentación como flujo de fragmentos."""
        result = await self.run(user_input)
        yield {"event": "sources", "data": []}
        for word in result["answer"].split(" "):
            yield {"event": "delta", "data": word + " "}
            await asyncio.sleep(0)
        yield {"event": "done", "data": "[DONE]"}
