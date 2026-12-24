"""Agente especializado en documentación técnica y diagramas.

Delega en el `DocumentationSkill` para generar manuales y diagramas Mermaid.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

from app.agent.skills.documentation_skill import get_documentation_skill
from app.core.constants import INTENT_DOCUMENTATION


class DocAgent:
    """Agente que responde con documentación técnica generada."""

    def __init__(self) -> None:
        self._skill = get_documentation_skill()

    async def run(self, user_input: str) -> dict[str, Any]:
        """Devuelve el índice de documentación disponible como respuesta."""
        result = await self._skill.execute(kind="index")
        return {
            "status": "ok",
            "answer": result["content"],
            "sources": [],
            "intent": INTENT_DOCUMENTATION,
        }

    async def stream(self, user_input: str) -> AsyncIterator[dict]:
        """Emite la documentación como flujo de fragmentos."""
        result = await self._skill.execute(kind="index")
        yield {"event": "sources", "data": []}
        for word in result["content"].split(" "):
            yield {"event": "delta", "data": word + " "}
            await asyncio.sleep(0)
        yield {"event": "done", "data": "[DONE]"}
